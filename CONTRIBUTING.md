# Contributing, CI Runs & Merge Guide

This repository uses a **branch-per-task**, **CI-gated Pull Request** workflow so `main` stays green at every phase.

---

## 1. Branching Strategy

- **`main`** — Always buildable and passing CI. Do not push feature code directly to `main`.
- **Task branches** — Create one branch per task from [TASK.md](TASK.md):
  ```
  task/<TASK-ID>-<short-description>
  ```
  Examples:
  - `task/P-01-process-struct`
  - `task/S-01-fcfs-scheduler`
  - `task/MEM-01-first-fit`
  - `task/UI-02-gantt-chart`

---

## 2. Commit Message Convention

Use [Conventional Commits](https://www.conventionalcommits.org/):
```text
<type>(<scope>): <concise summary>
```
- **Types:** `feat`, `fix`, `test`, `docs`, `refactor`, `chore`, `ci`
- **Scopes:** `engine`, `backend`, `frontend`, `bridge`, `ci`, `docs`

Examples:
- `feat(engine): implement FCFS scheduler and idle slice handling`
- `test(engine): add edge-case tests for equal arrival times`
- `feat(backend): add /api/v1/scheduling/run endpoint`

---

## 3. Running CI Checks Locally Before Pushing

Run the exact same checks that [`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs:

### C Engine (`engine/`)
```bash
cmake -S engine -B engine/build
cmake --build engine/build
ctest --test-dir engine/build --output-on-failure
```

### Python Backend (`backend/`)
```bash
cd backend
ruff check app tests
pytest
```

### React Frontend (`frontend/`)
```bash
cd frontend
npm ci
npm run build
```

---

## 4. Push, CI Run & Merge Steps

### Step 1: Sync `main` and create your task branch
```bash
git checkout main
git pull origin main
git checkout -b task/P-01-process-struct
```

### Step 2: Implement & verify locally
Make changes for **one task only**, write/update unit tests, and run the local checks above.

### Step 3: Commit & push to GitHub
```bash
git status
git add .
git commit -m "feat(engine): implement process struct and validation"
git push -u origin task/P-01-process-struct
```

### Step 4: Watch the GitHub Actions CI run
1. Open the repository on GitHub → click **Compare & pull request** (or go to the **Pull requests** tab).
2. Fill out the PR checklist (automatically loaded from `.github/pull_request_template.md`).
3. GitHub Actions automatically runs all 3 jobs on every push to your PR:
   - `engine` (CMake build + CTest)
   - `backend` (`ruff` + `pytest`)
   - `frontend` (`npm ci` + `npm run build`)
4. You can inspect logs under the **Actions** tab or directly inside the PR's **Checks** section.

### Step 5: If a CI check fails
- Click **Details** next to the failing job to read the error log.
- Fix the issue locally, re-run that check, then commit and push to the **same branch**:
  ```bash
  git add .
  git commit -m "fix(engine): resolve compiler warning in process.c"
  git push
  ```
- CI re-runs automatically on every push.

### Step 6: Merge into `main`
Once all 3 CI jobs are green (and reviewed if working in a team):
1. Click **Squash and merge** (recommended for a clean 1-task-per-commit history on `main`).
2. Confirm the merge and click **Delete branch**.
3. Update your local `main` before starting the next task:
   ```bash
   git checkout main
   git pull origin main
   ```

---

## 5. Recommended GitHub Branch Protection (Optional but Recommended)

On GitHub: **Settings → Branches → Add branch protection rule** for `main`:
- ✅ Require a pull request before merging
- ✅ Require status checks to pass before merging (`engine`, `backend`, `frontend`)
- ✅ Require branches to be up to date before merging
