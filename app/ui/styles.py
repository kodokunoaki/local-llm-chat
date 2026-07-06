PRIMARY_COLOR = "#14b8a6"
ACCENT_COLOR = "#f59e0b"
BACKGROUND_COLOR = "#090b10"
SURFACE_COLOR = "#11141b"
SURFACE_ALT_COLOR = "#171b24"
TEXT_COLOR = "#f4f7fb"
MUTED_TEXT_COLOR = "#98a2b3"
BORDER_COLOR = "#273142"
ERROR_COLOR = "#fb7185"
SUCCESS_COLOR = "#34d399"

GLOBAL_CSS = f"""
:root {{
    color-scheme: dark;
    --chat-bg: {BACKGROUND_COLOR};
    --chat-surface: {SURFACE_COLOR};
    --chat-surface-alt: {SURFACE_ALT_COLOR};
    --chat-text: {TEXT_COLOR};
    --chat-muted: {MUTED_TEXT_COLOR};
    --chat-border: {BORDER_COLOR};
    --chat-primary: {PRIMARY_COLOR};
    --chat-accent: {ACCENT_COLOR};
    --chat-error: {ERROR_COLOR};
    --chat-success: {SUCCESS_COLOR};
}}

html,
body,
#app,
.nicegui-content,
.q-layout,
.q-page-container,
.q-page {{
    height: 100%;
    overflow: hidden;
}}

body {{
    background:
        radial-gradient(circle at 12% 4%, rgba(20, 184, 166, 0.12), transparent 26rem),
        linear-gradient(135deg, #080a0f 0%, #10131a 55%, #090b10 100%);
    color: var(--chat-text);
    font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont,
        "Segoe UI", sans-serif;
    margin: 0;
}}

.q-page {{
    min-height: 0;
}}

.app-shell {{
    box-sizing: border-box;
    height: 100vh;
    max-height: 100vh;
    padding: 18px;
    gap: 18px;
    overflow: hidden;
}}

.settings-rail {{
    width: min(320px, 100%);
    border: 1px solid var(--chat-border);
    background: rgba(17, 20, 27, 0.86);
    backdrop-filter: blur(18px);
    border-radius: 8px;
    padding: 16px;
    max-height: calc(100vh - 36px);
    overflow-y: auto;
}}

.chat-panel {{
    border: 1px solid var(--chat-border);
    background: rgba(17, 20, 27, 0.78);
    backdrop-filter: blur(18px);
    border-radius: 8px;
    height: calc(100vh - 36px);
    min-height: 0;
    overflow: hidden;
}}

.topbar {{
    flex: 0 0 auto;
    min-height: 72px;
    padding: 16px 18px;
    border-bottom: 1px solid var(--chat-border);
    background: rgba(9, 11, 16, 0.46);
}}

.brand-title {{
    font-size: 18px;
    font-weight: 700;
    line-height: 1.2;
}}

.status-text {{
    color: var(--chat-muted);
    font-size: 13px;
}}

.status-dot {{
    width: 9px;
    height: 9px;
    border-radius: 999px;
    background: var(--chat-accent);
    box-shadow: 0 0 18px rgba(245, 158, 11, 0.54);
}}

.status-dot.connected {{
    background: var(--chat-success);
    box-shadow: 0 0 18px rgba(52, 211, 153, 0.54);
}}

.message-scroll {{
    flex: 1 1 auto;
    min-height: 0;
    height: auto;
    padding: 22px;
    overflow-y: auto;
    overscroll-behavior: contain;
}}

.message {{
    max-width: 820px;
    margin-bottom: 16px;
    animation: message-in 180ms ease-out;
}}

.bubble {{
    border: 1px solid var(--chat-border);
    border-radius: 8px;
    padding: 13px 15px;
    line-height: 1.55;
}}

.user-text {{
    white-space: pre-wrap;
}}

.assistant-markdown {{
    white-space: normal;
}}

.assistant-markdown p {{
    margin: 0 0 0.85rem;
}}

.assistant-markdown p:last-child {{
    margin-bottom: 0;
}}

.assistant-markdown pre {{
    margin: 0.85rem 0;
    padding: 12px;
    overflow-x: auto;
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 8px;
    background: rgba(3, 7, 18, 0.72);
}}

.assistant-markdown code {{
    color: #d1fae5;
    font-family: "JetBrains Mono", "SFMono-Regular", Consolas, monospace;
    font-size: 0.92em;
}}

.assistant-markdown :not(pre) > code {{
    padding: 1px 5px;
    border-radius: 5px;
    background: rgba(20, 184, 166, 0.16);
}}

.message.user {{
    margin-left: auto;
}}

.message.user .bubble {{
    background: rgba(20, 184, 166, 0.18);
    border-color: rgba(20, 184, 166, 0.34);
}}

.message.assistant .bubble {{
    background: rgba(23, 27, 36, 0.92);
}}

.message-label {{
    margin: 0 0 6px;
    color: var(--chat-muted);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0;
    text-transform: uppercase;
}}

.composer {{
    flex: 0 0 auto;
    padding: 14px 18px 18px;
    border-top: 1px solid var(--chat-border);
    background: rgba(9, 11, 16, 0.58);
}}

.composer .q-field__control {{
    min-height: 56px;
    border-radius: 8px;
    background: rgba(9, 11, 16, 0.72);
    color: var(--chat-text);
}}

.composer .q-field__marginal {{
    height: 56px;
}}

.composer .q-btn {{
    align-self: center;
    min-width: 106px;
    height: 56px;
    margin: 0;
}}

.composer .q-field__native,
.composer .q-field__input,
.composer textarea,
.composer input {{
    color: var(--chat-text) !important;
    caret-color: var(--chat-primary);
}}

.composer .q-field__native::placeholder,
.composer textarea::placeholder,
.composer input::placeholder {{
    color: var(--chat-muted) !important;
    opacity: 0.78;
}}

.composer .q-field__label {{
    color: var(--chat-muted);
}}

.control-caption {{
    color: var(--chat-muted);
    font-size: 12px;
    line-height: 1.35;
    margin-top: -8px;
}}

.auto-scroll-switch {{
    color: var(--chat-text);
    font-size: 14px;
    font-weight: 600;
}}

.auto-scroll-switch .q-toggle__label {{
    color: var(--chat-text);
}}

.chat-option {{
    gap: 6px;
}}

.chat-option .control-caption {{
    margin-top: 0;
}}

.section-title {{
    font-size: 13px;
    font-weight: 700;
    color: var(--chat-text);
    text-transform: uppercase;
    letter-spacing: 0;
}}

@keyframes message-in {{
    from {{
        opacity: 0;
        transform: translateY(7px);
    }}
    to {{
        opacity: 1;
        transform: translateY(0);
    }}
}}

@media (max-width: 860px) {{
    .app-shell {{
        height: 100dvh;
        max-height: 100dvh;
        padding: 10px;
    }}

    .settings-rail {{
        width: 100%;
        max-height: 34dvh;
    }}

    .chat-panel {{
        height: auto;
        flex: 1 1 auto;
    }}

    .message-scroll {{
        padding: 14px;
    }}
}}
"""
