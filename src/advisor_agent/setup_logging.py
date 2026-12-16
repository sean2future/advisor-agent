import logging
from rich.console import Console
from rich.logging import RichHandler


class GrayRichHandler(RichHandler):
    def render_message(self, record, message):
        rendered = super().render_message(record, message)
        rendered.stylize("grey75")
        return rendered


def configure_logging():
    root = logging.getLogger()
    root.setLevel(logging.INFO)

    # Install your custom handler on the root logger
    for handler in root.handlers[:]:
        root.removeHandler(handler)

    rich_handler = GrayRichHandler(
        console=Console(stderr=True),
        show_time=False,
        show_level=False,
        show_path=False,
    )

    rich_handler.setFormatter(
        logging.Formatter(
            "    [%(levelname)s] %(name)s - %(message)s"
        )
    )

    root.addHandler(rich_handler)

    # IMPORTANT: Remove IPKernelApp's independent handler
    # and make its records propagate to the root logger.
    ipkernel = logging.getLogger("IPKernelApp")

    for handler in ipkernel.handlers[:]:
        ipkernel.removeHandler(handler)

    ipkernel.propagate = True
    ipkernel.setLevel(logging.WARNING)