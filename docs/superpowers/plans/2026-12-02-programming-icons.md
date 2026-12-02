# Programming Icons Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the Programming & Software badges with a screenshot-style icon strip and add Julia.

**Architecture:** Use one externally rendered Skill Icons image in the existing README section. Preserve all current technologies and their order, then append Julia.

**Tech Stack:** Markdown, HTML-compatible GitHub README markup, Skill Icons

---

### Task 1: Replace The Badge List

**Files:**
- Modify: `README.md:29-38`

- [ ] **Step 1: Replace the existing badges**

Replace the nine Shields.io badge lines with:

```markdown
![Python, Java, C, JavaScript, HTML5, LaTeX, Vite, Docker, Cloudflare, and Julia](https://skillicons.dev/icons?i=python,java,c,js,html,latex,vite,docker,cloudflare,julia)
```

- [ ] **Step 2: Verify the image endpoint**

Run:

```bash
curl -L --fail --silent --show-error --output /dev/null 'https://skillicons.dev/icons?i=python,java,c,js,html,latex,vite,docker,cloudflare,julia'
```

Expected: exit status 0.

- [ ] **Step 3: Inspect the scoped diff**

Run:

```bash
git diff -- README.md
```

Expected: only the badge list under `### Programming & Software` is replaced.