# UPDATE – Morning  
*(Based on yesterday's work and challenges)*

---

**Yesterday I worked on**

- **My Tasks – Assignee:** There was an assignee dropdown issue. I fixed it so that for task types other than RFT the dropdown shows **project members**, and for RFTs it shows **workspace users**.
- **My Tasks – Following tab:** I implemented the **Following** tab so users can see all tasks they're following in one place.
- **Workspace config & field-level access:** I went through the workspace config and tested field-level access to see where it breaks. I found:
  - **Admin / Reporter sections** – not respecting the config at all.
  - **Assignee** – there's an issue with status.
  - **Followers** – works fine in every case I tested.
- **RCA:** I wrote a detailed RCA. The root cause: permission checks are using either old/previous roles or not using the config at all. The config is saving correctly in the DB and loading into the codebase, but the methods that actually deliver permissions are not using it.

**Challenges I faced**

- Pinpointing exactly where permissions stop following the config (admin/reporter vs assignee vs followers).
- Confirming that the problem is in how permissions are applied in code, not in saving or loading the config.

**Task for today**

- Wire the permission logic to the workspace config so admin/reporter sections and assignee (including status) respect the config that's already loading correctly.
