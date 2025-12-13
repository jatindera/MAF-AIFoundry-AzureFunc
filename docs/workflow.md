# ✅ **SDS Workflow Call Flow (Based on Your Logs)**

### **1. Function App Triggered**

* Azure Function **MyHttpTrigger** receives request.
* Logs:
  `SDS_COMPARE workflow invoked.`

---

# **2. Workflow Service Starts**

* Function passes:
  **workflow_name = SDS_COMPARE**
  **prompt = user message**

* Workflow Service loads the list of required agents from `WORKFLOWS`.

---

# **3. Agent Provisioning Begins**

For each agent in the workflow:

### **3.1 Check Local Database**

* Provisioner queries SQLite table for the agent record.

* If found →
  Logs: `[DB HIT] agent_name → foundry_id`

* If not found → it moves to Foundry lookup.

---

# **4. Azure AI Foundry Lookup**

For each agent not found in DB:

### **4.1 List existing assistants**

* Calls:

  ```
  GET /assistants
  ```
* If name matches → reuse existing assistant.

Logs:

```
[DB MISS] agent_name → Searching Foundry...
[FOUND] Found in Foundry → agent_name: asst_XXXX
```

If not found → proceed to creation.

---

# **5. Create Assistant in Foundry**

If agent does not exist:

* Calls:

  ```
  POST /assistants
  body = { name, instructions, model_id }
  ```
* Foundry returns `assistant_id`.

Logs:

```
[CREATE] Creating new Foundry agent: agent_name
[SAVED] agent_name → FoundryID=asst_XXXX
```

* ID saved into database.

---

# **6. Build MAF Runtime Agent**

For each Foundry agent ID:

* AzureAIAgentClient is created.
* MAF agent is constructed with:

  * instructions
  * model_id
  * tools (if any)
  * metadata

Logs:

```
[READY] MAF agent prepared: agent_name → asst_XXXX
```

---

# **7. Workflow Execution Begins**

MAF workflow engine starts executing supersteps:

```
Starting superstep 1
Completed superstep 1
...
Starting superstep 11
Completed superstep 11
```

Each superstep normally would:

* Send a message to the active agent
* Create a thread
* Post user message
* Start a run
* Stream results

Your logs show all of this.

---

# **8. Behind the Scenes (Per Agent Execution)**

For every agent:

### **8.1 Fetch assistant definition**

```
GET /assistants/asst_xxx
```

### **8.2 Create new thread**

```
POST /threads
```

### **8.3 Post message to thread**

```
POST /threads/{thread_id}/messages
```

### **8.4 Start a run**

```
POST /threads/{thread_id}/runs
```

### **8.5 Stream model output**

```
200 OK  (event-stream)
```

---

# **9. Final Workflow Completion**

After all nodes execute:

```
Workflow completed after 11 supersteps
```

Function returns the combined result.

---

# 🎯 **Ultra-Simple Visual Flow (Ready for Slides)**

```
User → HTTP Trigger (MyHttpTrigger)
      ↓
Workflow Service → SDS_COMPARE
      ↓
Agent Provision Service
      ↓
 ┌───────────────┐
 │  Local DB      │
 │  check agent   │
 └───────────────┘
      ↓  (hit/miss)
If MISS → Azure AI Foundry
      ↓
List Assistants → Create if not exists
      ↓
Save Foundry ID to DB
      ↓
Build MAF Agent Runtime
      ↓
Run Multi-Agent Workflow (supersteps)
      ↓
Collect outputs
      ↓
Return final SDS comparison response
```

---
