from collections.abc import Callable
from time import monotonic

from nicegui import ui

from app.core.config import settings
from app.core.utils import safe_markdown
from app.llm_client import LLMClient
from app.schemas import ChatMessage, ChatRole, ConnectionStatus, SamplingParams


class ChatInterface:
    def __init__(self, client: LLMClient) -> None:
        self._client = client
        self._messages: list[ChatMessage] = []
        self._sampling = SamplingParams(
            temperature=settings.default_temperature,
            top_p=settings.default_top_p,
            min_p=settings.default_min_p,
        )
        self._auto_scroll_enabled = True
        self._is_streaming = False
        self._message_column: ui.column | None = None
        self._prompt_input: ui.textarea | None = None
        self._send_button: ui.button | None = None
        self._clear_button: ui.button | None = None
        self._status_label: ui.label | None = None
        self._status_dot: ui.element | None = None
        self._live_response: ui.markdown | None = None

    def build(self) -> None:
        with ui.row().classes("app-shell w-full no-wrap max-[860px]:flex-col"):
            self._build_settings()
            with ui.column().classes("chat-panel grow"):
                self._build_topbar()
                self._message_column = ui.column().classes("message-scroll w-full")
                self._render_empty_state()
                self._build_composer()

        ui.timer(0.2, self.refresh_status, once=True)

    async def refresh_status(self) -> None:
        self._set_status(ConnectionStatus(connected=False, message="Checking model..."))
        status = await self._client.status()
        self._set_status(status)

    def _build_settings(self) -> None:
        with ui.column().classes("settings-rail shrink-0 gap-4"):
            ui.label("local-llm-chat").classes("brand-title")
            ui.label("Local model controls").classes("status-text")
            ui.separator()
            ui.label("Sampling").classes("section-title")
            self._slider(
                label="Temperature",
                value=self._sampling.temperature,
                minimum=0.0,
                maximum=2.0,
                step=0.05,
                caption="Higher = more random, lower = more focused.",
                on_change=self._set_temperature,
            )
            self._slider(
                label="Top-p",
                value=self._sampling.top_p,
                minimum=0.0,
                maximum=1.0,
                step=0.01,
                caption="Limits word choices to the most likely options.",
                on_change=self._set_top_p,
            )
            self._slider(
                label="Min-p",
                value=self._sampling.min_p,
                minimum=0.0,
                maximum=1.0,
                step=0.01,
                caption="Filters out unlikely words relative to the top choice.",
                on_change=self._set_min_p,
            )
            ui.separator()
            ui.label("Chat").classes("section-title")
            with ui.column().classes("w-full chat-option"):
                ui.switch(
                    "Auto-scroll",
                    value=self._auto_scroll_enabled,
                    on_change=self._set_auto_scroll,
                ).props("color=teal dense").classes("auto-scroll-switch")
                ui.label("Follow new tokens while the model responds.").classes(
                    "control-caption"
                )

    def _build_topbar(self) -> None:
        with ui.row().classes("topbar w-full items-center justify-between gap-4"):
            with ui.column().classes("gap-1"):
                ui.label("Chat").classes("brand-title")
                with ui.row().classes("items-center gap-2"):
                    self._status_dot = ui.element("span").classes("status-dot")
                    self._status_label = ui.label("Starting up...").classes(
                        "status-text"
                    )
            with ui.row().classes("items-center gap-2"):
                ui.button(
                    "Refresh",
                    icon="sync",
                    on_click=self.refresh_status,
                ).props("flat dense")
                self._clear_button = ui.button(
                    "Clear",
                    icon="delete_outline",
                    on_click=self.clear_messages,
                ).props("outline")

    def _build_composer(self) -> None:
        with ui.row().classes("composer w-full items-center gap-3"):
            self._prompt_input = (
                ui.textarea(
                    placeholder="Message your local model...",
                )
                .props("outlined autogrow rows=1")
                .classes("grow")
            )
            self._prompt_input.on("keydown.enter", self._handle_enter)
            self._send_button = ui.button(
                "Send",
                icon="send",
                on_click=self.send_message,
            ).props("unelevated color=teal")

    def _slider(
        self,
        *,
        label: str,
        value: float,
        minimum: float,
        maximum: float,
        step: float,
        caption: str,
        on_change: Callable[[float], None],
    ) -> None:
        with ui.column().classes("w-full gap-1"):
            with ui.row().classes("w-full justify-between items-center"):
                ui.label(label).classes("text-sm font-semibold")
                value_label = ui.label(f"{value:.2f}").classes("status-text")

            def update_value(event: object) -> None:
                new_value = float(getattr(event, "value"))
                value_label.text = f"{new_value:.2f}"
                on_change(new_value)

            ui.slider(
                min=minimum,
                max=maximum,
                step=step,
                value=value,
                on_change=update_value,
            ).props("label color=teal")
            ui.label(caption).classes("control-caption")

    async def _handle_enter(self, event: object) -> None:
        keyboard_event = getattr(event, "args", {})
        if keyboard_event.get("shiftKey"):
            return
        await self.send_message()

    async def send_message(self) -> None:
        if self._is_streaming or self._prompt_input is None:
            return
        prompt = self._prompt_input.value.strip()
        if not prompt:
            return

        self._prompt_input.value = ""
        user_message = ChatMessage(role=ChatRole.USER, content=prompt)
        assistant_message = ChatMessage(role=ChatRole.ASSISTANT, content="Thinking...")
        self._messages.extend([user_message, assistant_message])
        self._render_messages()
        await self._stream_assistant_response(assistant_message)

    def clear_messages(self) -> None:
        if self._is_streaming:
            return
        self._messages.clear()
        self._render_empty_state()

    async def _stream_assistant_response(self, assistant_message: ChatMessage) -> None:
        self._is_streaming = True
        self._set_busy(True)
        assistant_message.content = ""
        try:
            history = [
                message
                for message in self._messages
                if message is not assistant_message
            ]
            async for token in self._client.chat_completion_stream(
                history, self._sampling
            ):
                assistant_message.content += token
                self._update_live_response(assistant_message.content)
            if not assistant_message.content:
                assistant_message.content = "The model returned an empty response."
                self._update_live_response(assistant_message.content, force=True)
        except Exception as error:  # pylint: disable=broad-exception-caught
            assistant_message.content = f"I could not reach the local model: {error}"
            self._update_live_response(assistant_message.content, force=True)
            await self.refresh_status()
        finally:
            self._is_streaming = False
            self._set_busy(False)
            self._update_live_response(assistant_message.content, force=True)
            self._live_response = None

    def _render_empty_state(self) -> None:
        if self._message_column is None:
            return
        self._message_column.clear()
        with self._message_column:
            with ui.column().classes("message assistant"):
                ui.label("Assistant").classes("message-label")
                ui.label(
                    "Start a conversation when the model status turns green."
                ).classes("bubble")

    def _render_messages(self) -> None:
        if self._message_column is None:
            return
        self._message_column.clear()
        with self._message_column:
            for message in self._messages:
                role_class = "user" if message.role == ChatRole.USER else "assistant"
                label = "You" if message.role == ChatRole.USER else "Assistant"
                with ui.column().classes(f"message {role_class}"):
                    ui.label(label).classes("message-label")
                    if message.role == ChatRole.USER:
                        ui.label(message.content).classes("bubble user-text")
                    else:
                        assistant_bubble = ui.markdown(
                            safe_markdown(message.content)
                        ).classes("bubble assistant-markdown")
                        if message.content == "Thinking...":
                            self._live_response = assistant_bubble

    def _update_live_response(self, content: str, force: bool = False) -> None:
        if self._live_response is None:
            return
        now = monotonic()
        last_update = getattr(self._live_response, "_last_stream_update", 0.0)
        if not force and now - last_update < 0.05:
            return
        self._live_response.set_content(safe_markdown(content))
        setattr(self._live_response, "_last_stream_update", now)
        if self._auto_scroll_enabled:
            self._scroll_chat_to_bottom()

    def _scroll_chat_to_bottom(self) -> None:
        ui.run_javascript(
            """
            const chat = document.querySelector('.message-scroll');
            if (chat) chat.scrollTop = chat.scrollHeight;
            """
        )

    def _set_status(self, status: ConnectionStatus) -> None:
        if self._status_label is not None:
            self._status_label.text = status.message
        if self._status_dot is not None:
            if status.connected:
                self._status_dot.classes(add="connected")
            else:
                self._status_dot.classes(remove="connected")

    def _set_busy(self, is_busy: bool) -> None:
        for element in (self._send_button, self._clear_button):
            if element is not None:
                if is_busy:
                    element.disable()
                else:
                    element.enable()

    def _set_temperature(self, value: float) -> None:
        self._sampling = self._sampling.model_copy(update={"temperature": value})

    def _set_top_p(self, value: float) -> None:
        self._sampling = self._sampling.model_copy(update={"top_p": value})

    def _set_min_p(self, value: float) -> None:
        self._sampling = self._sampling.model_copy(update={"min_p": value})

    def _set_auto_scroll(self, event: object) -> None:
        self._auto_scroll_enabled = bool(getattr(event, "value"))
