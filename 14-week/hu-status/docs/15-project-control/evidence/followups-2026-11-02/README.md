# Login recovery visual reference — FE-09, 2026-11-02

The project user supplied this screenshot when assigning HU-FE-09. The red
outline identifies the native-style “Volver a cargar el acceso” control and
“Ir al inicio” link separated from the styled login card. It is a visual
defect reference, not a new executed acceptance or proof of its cause.

![User-supplied login recovery actions](login-recovery-actions.png)

The implementation must preserve useful error recovery and session guards
while correcting layout, shared styles, spacing, responsive behavior and
keyboard focus; it must not simply conceal real failures. Full tasks and
acceptance scenarios belong to issue #294.
