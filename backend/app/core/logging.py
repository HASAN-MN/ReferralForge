import logging, sys, structlog
def setup_logging() -> None:
    structlog.configure(processors=[structlog.processors.TimeStamper(fmt="iso"), structlog.processors.add_log_level, structlog.dev.ConsoleRenderer()], wrapper_class=structlog.make_filtering_bound_logger(logging.INFO))
    logging.basicConfig(format="%(message)s", stream=sys.stdout, level=logging.INFO)