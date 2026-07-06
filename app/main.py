from nicegui import app as nicegui_app
from nicegui import ui

from app.core.config import settings
from app.llm_client import LLMClient
from app.ui.components import ChatInterface
from app.ui.styles import GLOBAL_CSS, PRIMARY_COLOR


def create_page() -> None:
    ui.colors(primary=PRIMARY_COLOR)
    ui.add_css(GLOBAL_CSS)
    ChatInterface(LLMClient()).build()


@ui.page("/")
def index() -> None:
    create_page()


def main() -> None:
    nicegui_app.native.window_args["resizable"] = True
    ui.run(
        host=settings.app_host,
        port=settings.app_port,
        title="local-llm-chat",
        reload=False,
        show=False,
    )


if __name__ == "__main__":
    main()
