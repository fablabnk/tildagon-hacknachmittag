# 🔀 Team Git Workflow: Fork, Branch & Pull Request

To prevent merge conflicts across all 3 teams—and keep every team's app available on the FabLab Tildagons after today—follow this **1 Fork + Dedicated Team Folder** workflow.

---

## 1. Fork Once Per Team (Stage 1 / Early Stage 3)

1. **One person per team** clicks **Fork** on the top right of the main 42 Berlin repository.
2. On your forked repo on GitHub, go to **Settings → Collaborators** and add your 3 teammates so everyone can push to the same fork.
3. All teammates clone **the team fork** (not the upstream repo):

```bash
git clone https://github.com/<TEAMMATE_USER>/tildagon-42-berlin.git
cd tildagon-42-berlin
```

---

## 2. Create a Team Branch & App Folder

Never commit directly to `main`. Create a feature branch named after your team (defined in Stage 1):

```bash
git checkout -b <team-name>-app
```

Copy the working `hello42/` template into a new directory under `apps/<team-name>/` (leave `hello42/` untouched so other teams and future students still have a clean template):

```bash
mkdir -p apps
cp -r hello42 apps/<team-name>
```

### Update `apps/<team-name>/tildagon.toml` & `__init__.py`
Edit `tildagon.toml` so your app appears under your team's name in the badge launcher:

```toml
[app]
name = "Your App Name"
category = "42Berlin"
menu = "main"
wifi = false

[entry]
class = "YourTeamApp"
```
*(Make sure the class name in `__init__.py` and `__app_export__ = YourTeamApp` match `tildagon.toml`!)*

---

## 3. Test on Hardware & Commit Checkpoints

Push your team's folder to the badge using `make` or `mpremote`:

```bash
make push APP=apps/<team-name>
# or: mpremote fs cp -r apps/<team-name> :apps/ && mpremote reset
```

Commit working milestones regularly:

```bash
git add apps/<team-name>
git commit -m "feat(<team-name>): add IMU tilt control"
git push -u origin <team-name>-app
```

*(Tip: If two pairs on the same team are coding simultaneously, split into `<team-name>-ui` and `<team-name>-sensor` branches and merge into `<team-name>-app`).*

---

## 4. Submit Your Pull Request Before 17:00

Before **Stage 4 (Show & Tell)** starts at 17:00:

1. Push your final working code to your team fork: `git push`
2. Open your team fork on GitHub and click **Compare & pull request** targeting the upstream **42 Berlin `main` branch**.
3. In the PR description, include:
   * **Team Name & Members**
   * **One-Line Mission Goal** (from Stage 2)
   * **What Hexpansions / Sensors You Used**
   * **How to Run / Controls** (e.g., `[A]` to start, tilt to steer)
