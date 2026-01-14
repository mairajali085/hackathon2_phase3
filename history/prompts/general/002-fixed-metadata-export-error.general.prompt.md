---
id: 2
title: Fixed metadata export error
stage: general
date: 2026-01-10
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: master
user: Dell
command: user-request
labels: ["bug-fix", "nextjs", "metadata", "client-component"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - D:\TODO_APP\frontend\app\layout.tsx
 - D:\TODO_APP\frontend\components\shared\AuthWrapper.tsx
tests:
 - none
---

## Prompt

please integrate agents and skills and solve this errors Error:
  × You are attempting to export "metadata" from a component marked with "use client", which is disallowed. Either remove the export, or the "use client" directive. Read more: https://nextjs.org/
  │ docs/getting-started/react-essentials#the-use-client-directive
  │
  │
    ╭─[D:\TODO_APP\frontend\app\layout.tsx:9:1]
  9 │
 10 │ const inter = Inter({ subsets: ['latin'] });
 11 │
 12 │ export const metadata: Metadata = {
    ·              ────────
 13 │   title: 'Todo App',
 14 │   description: 'A premium todo application with beautiful UI/UX',
 15 │ };
    ╰────

## Response snapshot

Successfully fixed the Next.js metadata export error by separating server and client components. Removed the 'use client' directive from the root layout and created a separate client component wrapper for authentication functionality.

## Outcome

- ✅ Impact: Resolved Next.js metadata export error by properly separating server and client components
- 🧪 Tests: none
- 📁 Files: Updated layout.tsx to remove 'use client' and created AuthWrapper.tsx for client-side auth functionality
- 🔁 Next prompts: none
- 🧠 Reflection: Next.js App Router requires server components for metadata exports; client components must be nested within them

## Evaluation notes (flywheel)

- Failure modes observed: Mixing server component features (metadata export) with client component directives ('use client')
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): none