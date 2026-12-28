# Product backlog — TaskTracker API

The stories below are the raw material of TP2, Task 1: open one GitHub Issue
per story with the *User story* template, give each one the `type:story`
label, an estimate, and the acceptance criteria written as
*Given … when … then …*.

Stories 1 and 2 are implemented during TP2 itself (one per partner). The
others feed TP3 to TP8; keep them in the backlog and pull them when the
corresponding session needs a change to make.

---

## 1. Delete a task — 3 points — *TP2, partner A*
As an API client, I want to delete a task by its id, so that mistakes and
finished work disappear from my list.

- Given a task with id 1 exists, when I send `DELETE /tasks/1`, then the
  status is 204 and `GET /tasks` no longer lists it.
- Given no task with id 42 exists, when I send `DELETE /tasks/42`, then the
  status is 404.
- Given a task was deleted, when I delete it again, then the status is 404.

## 2. Filter the list by status — 3 points — *TP2, partner B*
As an API client, I want to list only the tasks that are done or only those
that are open, so that I can show the two in separate screens.

- Given one done and one open task, when I send `GET /tasks?done=true`, then
  only the done task is returned.
- Given the same data, when I send `GET /tasks?done=false`, then only the
  open task is returned.
- Given any data, when I send `GET /tasks?done=maybe`, then the status is 400.

## 3. Read one task — 2 points — *TP3*
As an API client, I want to fetch a single task by its id, so that I can
refresh one row without reloading the whole list.

- Given a task with id 1 exists, when I send `GET /tasks/1`, then the status
  is 200 and the body is that task.
- Given no task with id 42 exists, when I send `GET /tasks/42`, then the
  status is 404.

## 4. Reject unusable titles — 3 points — *TP3*
As a maintainer, I want the service to reject blank, non-string and overlong
titles, so that the data stays clean.

- Given a title of 121 characters, when I create a task, then the status is
  400 and the message names the limit.
- Given a title that is only spaces, when I create a task, then the status is
  400.
- Given a title with leading and trailing spaces, when I create a task, then
  the stored title is trimmed.

## 5. Report the running version — 2 points — *TP5*
As an operator, I want `/health` to report the version of the running build,
so that I can tell which release answers a request.

- Given the service is running, when I send `GET /health`, then the body
  contains the version of the installed package.
- Given a container built from tag `0.3.0`, when I send `GET /health`, then
  the version is `0.3.0`.

## 6. Survive a restart — 5 points — *TP5*
As a user, I want my tasks to still be there after the service restarts, so
that I do not lose my list.

- Given a task was created, when the service restarts, then `GET /tasks`
  still lists it.
- Given no database is configured, when the service starts, then it falls
  back to the in-memory store and still answers.

## 7. Readiness and liveness — 3 points — *TP6*
As an operator, I want the service to say when it is ready to receive
traffic, so that a rolling update causes no failed request.

- Given a Pod that is still starting, when the readiness probe runs, then it
  fails until the service answers `/health`.
- Given a rolling update, when I poll the service continuously, then no
  request fails.

## 8. Expose metrics — 3 points — *TP8*
As an operator, I want request counts and latencies in Prometheus format, so
that I can build a dashboard and alert on the error rate.

- Given some traffic, when I send `GET /metrics`, then the body contains
  `http_requests_total` and `http_request_duration_seconds`.
- Given a request that fails, when I read the metrics, then the counter for
  status 500 has increased.

## 9. Correlate logs with requests — 2 points — *TP8*
As an on-call engineer, I want every log line to carry a request identifier,
so that I can follow one request through the logs.

- Given a request with an `X-Request-ID` header, when it is logged, then the
  log line carries that identifier.
- Given a request without the header, when it is logged, then the service
  generated an identifier and returned it in the response.

## 10. Page the on-call engineer — 2 points — *TP8*
As an on-call engineer, I want an alert when the error rate passes the
threshold, so that I hear about an incident before the users complain.

- Given the error rate stays above 5 % for two minutes, when the rule is
  evaluated, then an alert is firing in Alertmanager.
- Given the error rate returns to zero, when the rule is evaluated again,
  then the alert resolves.
