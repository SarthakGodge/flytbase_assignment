# 5-8 Minute Walkthrough Script

Use your own voice. Keep the application visible for most of the recording. The suggested timing is about 80% prototype demonstration and 20% development process, matching the assignment guidance.

## 0:00-0:35 - Opening

"Hi, this is my Drone Security Analyst prototype for the FlytBase Agentic AI Engineer assignment. The goal is to turn timestamped drone observations and telemetry into a searchable security timeline and actionable alerts. To keep the prototype reproducible, I used the text-described frame simulation allowed in the brief. This version does not connect to a physical drone or process raw video pixels."

## 0:35-1:15 - Architecture

Open **Architecture & Notes**.

"The pipeline has six stages: simulated input validation, frame-description analysis, cross-frame context, independent security rules, SQLite indexing, and a retrieval-based dashboard. Perception and alert policy are separate, so a future visual detector can replace the text analyzer without rewriting the storage or rule engine."

## 1:15-2:15 - Run the scenario

Open **Run Simulation** and click **Run sample scenario**.

"The sample contains 18 observations covering normal daytime activity and overnight events. It includes a white sedan, a blue Ford F150 that visits more than once, a person in a restricted area, a person standing near the main gate across multiple observations, an after-hours van, and a low drone battery reading."

## 2:15-3:10 - Overview and event context

Open **Overview**, then **Event Logs**.

"The overview metrics come from the database, not static labels. In Event Logs, each observation is linked to a frame, timestamp, location, activity and object key. The context manager uses the described vehicle attributes to group repeated vehicle observations. This is attribute-based matching in simulated data, not visual re-identification."

Show the repeated-object summary and the blue Ford F150 records.

## 3:10-4:20 - Alerts

Open **Security Alerts**.

"The alert engine evaluates the entire session. A person standing at the main gate across observations spanning at least three minutes triggers a high-priority loitering alert. A person in the restricted equipment yard triggers a separate high-priority alert. A vehicle entering between 10 PM and 6 AM triggers an after-hours alert, and low battery telemetry triggers a drone safety alert. Each alert includes evidence frame IDs."

Open the loitering alert and show its evidence frames.

## 4:20-5:15 - Frame search

Open **Frame Explorer**. Filter object type to vehicle and description keyword to `f150`.

"The frame index can be searched by object type, text, location and time. Selecting a frame shows the original simulated description and associated telemetry, including location and altitude. This is the queryable frame-by-frame index requested in the assignment."

## 5:15-6:10 - Ask the Agent

Open **Ask the Agent**. Ask the prepared questions.

"The question interface retrieves matching records from the event and alert index. For example, it can return the Ford F150 observations, identify the loitering alert and list after-hours entries. In this prototype, responses are deterministic and database-grounded rather than free-form LLM outputs, so they are repeatable and traceable to stored evidence."

## 6:10-6:55 - Development process and testing

Show the project structure or terminal with the test command.

"I separated the code into modules for simulation, analysis, context, alert rules, storage and retrieval. I used an AI coding assistant to help draft the decomposition, parser, alert logic and test cases, then reviewed the rules against the sample scenario. I tested object extraction, SQLite indexing, loitering, after-hours entry, low battery, frame search, question answering and telemetry persistence."

Run or show:

```powershell
python -m unittest discover -s tests -v
```

## 6:55-7:30 - Limitations and next steps

"The main limitation is that this prototype processes textual frame descriptions rather than raw video. The next step would be to integrate a real video stream, object detector and multi-object tracker, preserve frame clips in object storage, move metadata to managed PostgreSQL, and add authentication, audit logging and operator acknowledgement. The alert policy would remain independently testable. Thank you."

## Before recording

- Replace the sample dataset with any improved scenario you validate.
- Ensure the app is running and reset to the scenario you intend to show.
- Close unrelated windows and hide API keys or personal information.
- Capture the screen and microphone together.
- Confirm the finished recording is between 5 and 8 minutes and the audio is clear.
