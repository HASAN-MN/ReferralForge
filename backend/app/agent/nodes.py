from __future__ import annotations
import re, json
from app.agent.state import AgentState
from app.agent.prompts import DRAFT_EMAIL, DRAFT_LINKEDIN, CRITIQUE_RUBRIC
from app.integrations.llm import get_llm
from app.config import settings

def _extract_json(text: str) -> dict:
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m: raise ValueError("No JSON found in LLM response")
    return json.loads(m.group(0))

async def draft_outreach(state: AgentState) -> dict:
    llm = get_llm(purpose="draft")
    channel = state["contact"]["channel"]
    drafts = dict(state["drafts"])
    if channel == "email":
        prompt = DRAFT_EMAIL.format(candidate_name=state["candidate"]["name"], contact_name=state["contact"]["name"] or "hiring team", contact_role=state["contact"]["role"] or "hiring manager", company=state["job"]["company"], job_title=state["job"]["title"], job_location=state["job"]["location"], job_url=state["job"]["url"], job_description=state["job"]["description"][:1500], score=state["match_analysis"]["score"], strengths=", ".join(state["match_analysis"]["strengths"][:3]), gaps=", ".join(state["match_analysis"]["gaps"][:2]), evidence=state["match_analysis"]["evidence"] or "")
        resp = await llm.ainvoke(prompt)
        payload = _extract_json(resp.content)
        drafts["email_subject"], drafts["email_body"] = payload["subject"], payload["body"]
    else:
        prompt = DRAFT_LINKEDIN.format(contact_name=state["contact"]["name"] or "the team", company=state["job"]["company"], job_title=state["job"]["title"])
        resp = await llm.ainvoke(prompt)
        payload = _extract_json(resp.content)
        drafts["linkedin_note"] = payload["note"]
    return {"drafts": drafts}

async def self_critique(state: AgentState) -> dict:
    llm = get_llm(purpose="draft")
    channel = state["contact"]["channel"]
    critique = dict(state["critique"])
    log = list(critique.get("log", []))
    subject = state["drafts"].get("email_subject", "") if channel == "email" else ""
    body = state["drafts"].get("email_body", "") if channel == "email" else state["drafts"].get("linkedin_note", "")
    
    prompt = CRITIQUE_RUBRIC.format(subject=subject, body=body)
    resp = await llm.ainvoke(prompt)
    payload = _extract_json(resp.content)
    
    passed = bool(payload.get("passed", False))
    errors = payload.get("errors", []) or []
    log.append({"attempt": critique["retries"] + 1, "passed": passed, "errors": errors})
    
    critique["log"], critique["retries"] = log, critique["retries"] + 1
    critique["status"] = "passed" if passed else "failed"
    critique["errors"] = errors
    return {"critique": critique}

def route_after_critique(state: AgentState) -> str:
    if state["critique"]["status"] == "passed": return "finalize"
    if state["critique"]["retries"] >= settings.CRITIQUE_MAX_RETRIES: return "finalize"
    return "redraft"

async def finalize(state: AgentState) -> dict: return {}