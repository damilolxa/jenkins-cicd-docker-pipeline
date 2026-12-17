# Jenkins CI/CD Pipeline: Python App to Docker Hub

A Jenkins pipeline that takes a Python app from a code push to a tested Docker image in a private Docker Hub repository. On every run it lints the code, runs the unit tests, builds the image, starts it to make sure it actually works, and pushes it with a versioned tag.

This is a clean rebuild of the Jenkins CI/CD Delivery Project from my IT Operations training at FDM Group.

## Pipeline

```
 push ─► Checkout ─► Install & lint ─► Test ─► Build image ─► Smoke test ─► Push to Docker Hub
                       (flake8)       (pytest,   (tagged 1.0.<build>)   (curl /health)   (main branch only)
                                      JUnit report)
```

| Stage | What happens |
|---|---|
| Install and lint | Creates a virtual environment and runs `flake8` |
| Test | Runs `pytest` and publishes results to Jenkins so failures show up per test |
| Build image | `docker build` tagged with the build number and `latest` |
| Smoke test | Starts the container and checks `/health` before anything gets pushed |
| Push | Logs in with a Jenkins credential and pushes both tags (only from `main`) |
| Cleanup | Always logs out and removes local images so the Jenkins server doesn't fill up |

## The app

A small to-do API in Flask:

| Method | Path | Does |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/tasks` | List tasks |
| POST | `/tasks` | Create a task: `{"title": "..."}` |
| PATCH | `/tasks/<id>` | Mark done |
| DELETE | `/tasks/<id>` | Delete |

## Set it up

1. **Jenkins:** install the Pipeline, Git, Credentials Binding, and JUnit plugins. The Jenkins machine needs Docker and Python 3.
2. **Docker Hub:** create a repository (private is fine) and an access token under Account Settings → Security.
3. **Jenkins credential:** Manage Jenkins → Credentials → add a *Username with password* credential with ID `dockerhub-creds`, using your Docker Hub username and the access token.
4. **Jenkinsfile:** change `IMAGE_NAME` to `your-username/todo-api`.
5. **Job:** create a Pipeline (or Multibranch Pipeline) job pointing at this repo, using the `Jenkinsfile` from SCM.

## Run it locally

```bash
python3 -m venv venv && . venv/bin/activate
pip install -r requirements-dev.txt
pytest -v

docker build -t todo-api:dev .
docker run -p 5000:5000 todo-api:dev
curl -X POST localhost:5000/tasks -H 'Content-Type: application/json' -d '{"title":"try it"}'
```

## What I practiced

- Writing a declarative Jenkinsfile with stages, `when` conditions, and `post` actions
- Keeping secrets out of code with Jenkins credentials and `--password-stdin`
- Testing before building and smoke-testing before shipping, so broken images never reach the registry
- Versioning images by build number
- Cleaning up after every build

## Tools

Jenkins, Docker, Docker Hub, Python (Flask, pytest, flake8), Git, Bash
