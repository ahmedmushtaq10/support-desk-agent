# Code style

Keep code easy to scan in every language. Use the language's native syntax and follow any file-specific formatter or tooling rules. Leave a blank line between distinct steps, keep related statements together, and wrap long expressions, arguments, and data structures onto separate lines. Prefer clear names and early returns when they reduce nesting. Avoid dense one-liners.

## Python

- Use four spaces per indentation level and keep each block body on its own line.
- Leave two blank lines between top-level functions and classes. Inside functions, separate distinct steps with a blank line.
- Use parentheses to wrap long conditions and calls. When a call or collection spans several lines, put each argument or item on its own line and use trailing commas where appropriate.

## Comments

- Use the comment syntax of the file's language, including `#` in Python, `//` in JavaScript and TypeScript, `<!-- ... -->` in HTML, and `/* ... */` in CSS. Keep formats that do not support comments valid and explain those files in nearby documentation.
- For new code and meaningful edits, explain why a decision was made, what crosses a boundary, or what a reader might otherwise miss. Use short section comments to orient readers in longer files.
- Explain unfamiliar concepts in plain language. Avoid restating clear names or commenting every line. Update or remove comments when the code they describe changes.

## Fallback behavior

- Avoid fallback logic by default across all languages and layers. Prefer explicit inputs and clear errors when an operation cannot proceed.
- Add a fallback only when a concrete requirement makes it necessary, such as preserving user data or keeping an essential workflow available. Keep it narrow and document what triggers it and why it is needed.
- Do not silently substitute values or continue with partial results when doing so would hide an error or mislead the user.

## Configuration

- Keep environment-specific backend settings in the process environment or the ignored local `.env`. Document every supported setting in `.env.example` using safe examples and empty secret fields.
- Use explicit settings. Report missing required settings clearly and disable optional features when unconfigured.
- Keep real API keys and other secrets out of Git and browser code. Never overwrite an existing local `.env` when updating the template.

## Security walkthroughs

- Split security lessons into two stages. First, explain the vulnerable approach, the missing security check, and the impact. Where appropriate, show a short, clearly labeled illustrative before snippet outside the runnable app.
- End the first stage after the walkthrough. Wait for the user to explicitly request the secure implementation before modifying the app.
- In the second stage, apply the fix, explain how it closes the gap, and verify that the security control works and the normal workflow still succeeds.

## JavaScript and TypeScript

- Use four spaces per indentation level and put opening braces for code blocks on their own line (Allman style).
- Put single-statement conditional bodies on their own indented line. Leave a blank line after a completed block. Keep consecutive closing braces and closing punctuation together.
- Prefer named functions for substantial handlers and reusable logic. Keep short callbacks inline when clear. Reuse function references where identity matters.

## HTML and CSS

- Indent nested HTML elements consistently. Wrap long tags across lines when it helps readability.
- Use four spaces in CSS, one declaration per line, and a blank line between rules. Put grouped selectors on separate lines and indent rules inside at-rules.
