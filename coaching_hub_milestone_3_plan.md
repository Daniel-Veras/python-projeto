# Implementation Plan — Coaching Hub Milestone 3 (Client Program Setup)

**Milestone:** `3 Client Program Setup` · Project **Coaching Hub V1**
**Tickets:** JJ-1968, JJ-1969, JJ-1970, JJ-1971, JJ-1972, JJ-1990, JJ-2027, JJ-1994, JJ-1995
**Figma file:** one file, key **`FKPsWVyoifJWXUEay4eA1T`** (the `-V1-` vs non-`-V1-` slug in ticket
URLs is cosmetic — same file). Milestone-3 screens cluster near the section banner
**`2205-27097`** ("V1- Milestone 3: Client Program Setup"). See §11.6 before pulling any frame.
**Entry-page frames confirmed (JJ-1968):** `482:12279` (empty), `484:12572` (populated/expanded), `578:19672` (mixed collapse), `2087:29338` (card hover)

> This milestone builds the **client side** of Coaching Hub: assigning a program to a client
> (from a template or from scratch), the assigned-program details page, its module editing,
> and the draft-state scaffolding for missions, scheduling config, and calendar. It sits on
> top of the **template side** already delivered in Milestone 2.3 (`HubProgramTemplate` +
> modules + children, `CoachingHub::ProgramTemplatesController`, duplicate service, history).

> **Design update (2026-07-13, from Rafaela — US changes on 3.5 / 3.6):** two module-save UX
> changes are now folded in below:
> 1. **"Module saved" confirmation pop-up is removed** on both **3.5 (JJ-1972)** and
>    **3.6 (JJ-1990)** — replaced by a **success toast shown for 2 seconds** (no blocking modal).
> 2. **"Leave without saving" pop-up rule was revised** on 3.6 (JJ-1990). The exact revised
>    copy/trigger isn't in the note — **pull it from the updated ticket + Figma before building.**
>
> Also confirmed on **3.5**: the module **three-dot menu = `Edit` · `Delete` · `Move to Chain`
> _or_ `Make Independent`** (the move option is contextual to the module's current section).
> ⚠️ **Cross-cutting:** the same pop-up→toast change likely also applies to the already-shipped
> **Templates** side (M2.3), which still uses the old pop-up — see **§11.7** (Rafaela is
> confirming this scope with Claudio).

> **US update (2026-07-13, Daniel — 3.3 / 3.4 / 3.5 ticket edits):** these are the
> **`Leave without saving?`** confirmation pop-up (distinct from the removed *"Module saved"*
> success pop-up above — do not conflate the two):
> 1. **JJ-1972 (3.5)** now explicitly requires the **`Leave without saving?` confirmation pop-up
>    when the user clicks `Cancel` while editing a module** (and on dirty navigation away/back).
>    Copy = same as Milestone 2. This **resolves the "revised leave-without-saving" uncertainty**
>    in Rafaela's note above: the rule is the standard **M2 pop-up**, not a new variant.
> 2. **JJ-1971 (3.4)** adds the **same `Leave without saving?` pop-up** on `Cancel` / dirty-exit of
>    the **Edit Program** modal (no changes made ⇒ exit immediately, no pop-up).
> 3. **JJ-1970 (3.3)** now specifies **New Module** properly: the button opens the **full-page
>    module creation form** (same structure/sections/fields/tooltips/validations/rich-text/Tool Kit/
>    image-crop/save-or-leave as **JJ-1611**), and after a successful save returns to the program
>    page, placing the new module in the section matching its `Module Type`. (Overlaps JJ-1990's
>    create-module flow — build the shared form once.)
> The removed *"Module saved"* success pop-up → 2 s toast (item 1 of Rafaela's note) is unchanged.

---

## 1. Scope at a glance

| Ticket | Title | Core deliverable |
|--------|-------|------------------|
| **JJ-1968** | 3.1 Coaching Hub tab + Programs entry page | New 5th client-profile tab; programs list grouped by caregiver (draft cards); empty state |
| **JJ-1969** | 3.2 Assign Program modal | `Assign Program to Client` modal, `Use Template` / `Start from Scratch` tabs, validations, draft creation |
| **JJ-1970** | 3.3 Assigned Program page (Draft, from template) | Full program page: header, sessions overview, progress, filters, Program Flow, chain + independent modules |
| **JJ-1971** | 3.4 Program actions: Edit Program + History | Edit-overview modal, program history (reuse PaperTrail pattern) |
| **JJ-1972** | 3.5 Module actions: move / details / edit / delete | Chain↔independent moves, details modal, full-page edit, delete + reorder |
| **JJ-1990** | 3.6 From-scratch program + first module | Empty program landing; first `Create New Module` full-page flow |
| **JJ-2027** | 3.7 Program Actions dropdown + Mission Activity modal | `View Missions` modal grouped by module |
| **JJ-1994** | 3.8 Schedule Requests + Session Configuration | Pop-up (Requests / Session Configuration tabs), per-session-type clinical setup |
| **JJ-1995** | 3.9 Calendar view | Program Calendar modal, empty month/week views |

**Cross-cutting theme:** every assigned program is created in **`Draft`** status. Much of this
milestone renders draft-only "zero" states (0 sessions, `Not Scheduled`, `Not Started`,
0% progress). Active/scheduling behaviour is explicitly deferred to later milestones
(JJ-2050 and others).

---

## 2. Architecture decisions

### 2.1 Where the client Coaching Hub lives
- The existing `CoachingHubController` (`resource :coaching_hub`) is the **practice-level** hub
  (Dashboard / Program Templates / Settings). **Do not overload it.**
- The client hub is **nested under the client**. Add a new namespace `Clients::CoachingHub::*`
  under the existing `resources :clients` block in `config/routes.rb`.
- Reuse the client chrome: `_client_navbar.html.erb`, `_client_header.html.erb`, the
  `app-subnav` classes, breadcrumb partial, and the existing `active_tab` mechanism.

### 2.2 The new client-profile tab (JJ-1968)
`app/views/clients/_client_navbar.html.erb` builds tabs in order. Insert **Coaching Hub as the
5th tab — after `:sessions` (line 9) and before the fidelity `:coaching`/Performance tab
(line 10)**:

```erb
<% tabs << { key: :coaching_hub, label: t("clients.navbar.coaching_hub"),
             path: client_coaching_hub_path(client), id: "coaching-hub" } if can_access_coaching_hub?(client) %>
```

Add `active_tab: :coaching_hub` on the new pages. Add a `can_access_coaching_hub?` helper
mirroring the existing `can_access_*` helpers + a Pundit check (see §5).

### 2.3 Reuse from the template side
The assigned-program module editor (JJ-1972, JJ-1990) is **the template module editor with a
different parent**. Reuse, don't fork:
- Stimulus controllers already built in Milestone 2.3: `coaching-hub-unsaved-changes`,
  `hub-module-section-nav`, `hub-char-counter`, `hub-module-sortable`.
- The 7-section module form layout (Overview / Keep in Mind / Agenda / Missions / Tool Kit /
  Notes for Care Team / Hub Session), rich-text 300-char behaviour, Tool Kit upload + crop,
  grouped Hub Session Type `<optgroup>` select, leave-without-saving + delete-confirm modals.
- **Recommendation:** extract the shared form body into a partial that takes the parent
  polymorphically (`local_assigns[:module_parent]`) so both `program_template_modules` and the
  assigned `program_modules` render the same `_form` sections.

### 2.4 Assignment = snapshot copy
Assigning from a template **deep-copies** the template into client-owned rows (so later template
edits don't cascade — this matches the `VERSIONING_NOTE` contract in the template model). This is
the same shape as `CoachingHub::DuplicateTemplateService` but the destination is an
**assigned program**, not a template. Extract a shared copy routine or a second service.

---

## 3. Data model (new migrations & models)

All tables are `acts_as_tenant`-scoped (account_id), `has_paper_trail`, and follow the existing
`hub_*` naming. New module `CoachingHub` is implied by controllers, but models keep the flat
`Hub*` prefix to match `HubProgramTemplate`.

### 3.1 Core assigned-program tables

**`hub_assigned_programs`** (JJ-1969/1970/1990)
| Column | Type | Notes |
|--------|------|-------|
| `client_id` | fk | belongs_to :client |
| `client_contact_id` | fk | belongs_to caregiver contact (**`ClientContact`**, table `client_contacts`); see §11.1 — **not** the legacy `caregivers` table |
| `hub_program_template_id` | fk, nullable | source template; NULL when from-scratch |
| `title` | string | unique per client (case-insensitive) |
| `description` | text / ActionText | 300-char UI limit |
| `status` | string | default `draft`; `STATUSES = %w[draft active]` (M11 adds inactive/archived) — see §3.4/§11.4 |
| `created_by_id` / `updated_by_id` | fk account_user | |
| `modules_count` | integer | counter cache |

Validations: `title` presence + case-insensitive uniqueness **scoped to `client_id`**
(message `This template title already exists`); `client_contact_id` presence
(message `Required field`).

**Eligible-caregiver source (JJ-1969/1971):** `client.caregiver_contacts` — i.e.
`client.client_contacts.caregivers`, the existing scope `where(is_caregiver: true)` on
`ClientContact`. The "Caregiver toggle" in the ticket = the **`is_caregiver`** boolean.

**`hub_assigned_program_modules`** (JJ-1970/1972/1990)
| Column | Type | Notes |
|--------|------|-------|
| `hub_assigned_program_id` | fk | parent |
| `title` | string | unique within program (`A module with this title already exists` / `This module title already exists`) |
| `description` | ActionText | required |
| `keep_in_mind` / `notes_for_care_team` | ActionText | optional |
| `module_type` | string/enum | `chain` \| `independent`; template copies default `chain` |
| `position` | integer | chain sequence (independent modules ignore/segregate) |
| `sessions_count` | integer | counter cache for badge |

**Child tables (mirror template children), parented to assigned modules:**
- `hub_assigned_module_agenda_items`
- `hub_assigned_module_missions` (name + rich-text description)
- `hub_assigned_module_toolkit_items` (file/link, file_title, description, thumbnail + type)
- `hub_assigned_module_hub_sessions` (name, `hub_session_type_id`, position)

> **Design choice to make explicit before coding:** mirror tables (above) **vs.** making the
> existing `hub_module_*` child tables polymorphic (`module` belongs_to chain/independent).
> Recommendation: **mirror tables** — cleaner isolation, no risk to the shipped template side,
> and the copy service is straightforward. Trade-off is four near-duplicate models; mitigate
> with a shared concern (`HubModuleContent`) mixed into both sides.

### 3.2 Session configuration (JJ-1994)

**`hub_program_session_configurations`**
| Column | Type | Notes |
|--------|------|-------|
| `hub_assigned_program_id` | fk | one row per Hub Session **Type** actually used in the program |
| `hub_session_type_id` | fk | |
| `primary_role` | string/fk | required; from `account.organization_roles` (see §11.3) |
| `secondary_roles` | jsonb/array | optional; excludes `primary_role`; also `account.organization_roles` |
| `recurrence_quantity` | integer | required, ≤ 9 digits |
| `recurrence_cadence` | string/enum | `per_week` \| `per_month` |

Role dropdowns source from **`client.account.organization_roles.ordered`** (`OrganizationRole` —
plain `name` + `position`, no active/archived flag). "Missing configuration" = there exists a
distinct `hub_session_type_id` referenced by
any module session in the program with **no** completed config row → drives the warning banner.
Rows for a session type disappear when all meetings using it are deleted (compute the used-type
set live).

### 3.3 Sessions / calendar (JJ-1970 overview, JJ-1995 calendar)
This milestone only needs **derived/zero** data. Do **not** build a scheduling engine.
- "Sessions overview" counts = number of `hub_assigned_module_hub_sessions` in the program;
  all buckets except total are `0`; in Draft everything is `Not Scheduled`.
- Calendar (JJ-1995) renders an **empty** month/week grid — no meeting model required yet.
  Introduce a real scheduled-meeting model only when JJ-2050 lands.

### 3.4 Enums / status vocab
- **Program:** plain `string` column, default `draft`. Model constant `STATUSES = %w[draft active]`
  this milestone (`active` first written in M4/JJ-2036); `inactive`/`archived` added in M11 — see
  §11.4. Only `draft` is written during Milestone 3.
- **Session/module:** `Not Scheduled`, `Pending Scheduling`, `Scheduled`, `In Progress`, `Done`.
- **Mission:** `Not Started`, `In Progress`, `Completed`, `Need Support`.

Define all as constants/enums now; render the draft subset only.

---

## 4. Routing

Inside the existing `resources :clients do … end` block:

```ruby
resource :coaching_hub, only: [:show], controller: "clients/coaching_hub" do
  resources :programs, only: [:show, :create], controller: "clients/coaching_hub/programs" do
    member do
      get   :edit_overview      # JJ-1971 modal
      patch :update_overview    # JJ-1971
      get   :history            # JJ-1971
      get   :program_flow       # JJ-1970 panel (turbo frame)
      get   :missions           # JJ-2027 Mission Activity modal
      get   :schedule_requests  # JJ-1994 pop-up
      get   :session_configuration
      patch :session_configuration, action: :update_session_configuration
      get   :calendar           # JJ-1995 modal
    end
    resources :modules, only: [:new, :create, :show, :edit, :update, :destroy],
              controller: "clients/coaching_hub/program_modules" do
      collection { patch :reorder }          # chain reorder + section moves
      member     { patch :move }             # make_independent / move_to_chain
    end
  end
  # assign modal:
  get  "assign_program", on: :member   # JJ-1969 modal (new)
end
```

**Caregiver eligibility source** (JJ-1969/1971): `client.caregiver_contacts`
(= `client.client_contacts.caregivers`, scope `where(is_caregiver: true)` on `ClientContact`).
No new column needed — `is_caregiver` already exists and is indexed.

---

## 5. Controllers, policies, authorization

- `Clients::CoachingHubController#show` — renders the entry page (JJ-1968). Loads programs
  grouped by caregiver: `policy_scope(client.hub_assigned_programs).includes(:client_contact)` →
  group in the view/presenter. Empty state when none.
- `Clients::CoachingHub::ProgramsController` — `create` (assign, JJ-1969/1990), `show`
  (assigned program page, JJ-1970/1990), overview edit/history (JJ-1971), missions (JJ-2027),
  schedule requests / session config (JJ-1994), calendar (JJ-1995).
- `Clients::CoachingHub::ProgramModulesController` — new/create/show/edit/update/destroy,
  reorder, move (JJ-1970/1972/1990).
- **Pundit:** add `HubAssignedProgramPolicy` and `HubAssignedProgramModulePolicy`. Gate on the
  existing `coaching_hub` permission **and** the user's access to the client
  (`can_access_client_profile?`). Add `can_access_coaching_hub?(client)` helper.
- All queries wrapped by `acts_as_tenant`; never load a program outside `client.account`.

---

## 6. Per-ticket breakdown

### JJ-1968 — Coaching Hub tab + Programs entry page
**Frames:** `482:12279`, `484:12572`, `578:19672`, `2087:29338`
- Navbar: insert 5th tab (§2.2). Breadcrumb `Client / Coaching Hub`.
- Page `clients/coaching_hub/show`: header **Coaching Hub Programs** + summary
  `N Caregivers · N Programs`; `Assign Program` button (wired in JJ-1969).
- **Empty state:** italic `No programs have been assigned to a caregiver yet.`
- **Populated:** one collapsible **group per caregiver** — initials chip (`#323050`), name,
  `N Draft` count, chevron. Expanded shows program **cards**: title, `N Modules`, `DRAFT`
  badge (`#E5E7EB`/`#374151`). Card is clickable → assigned program page (JJ-1970).
- Collapse/expand: Stimulus toggle (`hub-caregiver-group`), chevron rotates −90° collapsed.
- Card hover state: bg `rgba(254,243,232,.5)`, border `rgba(222,152,93,.5)`.
- Depends on JJ-1969 model for real cards; ship shell + empty state first, cards light up
  once `HubAssignedProgram` exists.

### JJ-1969 — Assign Program modal
- `Assign Program` opens modal (Turbo Frame): title `Assign Program to Client`, subtitle
  `Choose a template or start from scratch to create a new draft program.`, `X` + `Cancel` + `Assign`.
- Two tabs; switching **discards** the other tab's input (no draft saved).
- **Use Template:** `Program Template` (all active templates from practice hub) → `Caregiver`
  (eligible = `client.caregiver_contacts`) → `Program Title` (prefilled from template title,
  editable). Info tooltips (caregiver + title copy verbatim from AC). 75-char display truncation.
- **Start from Scratch:** `Program Title` → `Caregiver` → `Description` (300-char + counter).
- **Validations (on Assign click only):** caregiver required (`Required field`, red border);
  title unique per client (`This template title already exists`, error state). If
  template+caregiver combo already assigned → auto-append `-copy` to title.
- On success: create **draft** program (deep-copy template modules for Use Template; empty for
  Scratch) → redirect/open the new program page (JJ-1970 / JJ-1990).
- Service: `CoachingHub::AssignProgramService` (wraps the template→assigned copy).

### JJ-1970 — Assigned Program page (Draft, from template)
- Breadcrumb `Client / Coaching Hub / Program`; back link `Back to Coaching Hub`.
- Header: title + `Draft` status badge + three-dot (`Edit Program`, `History` → JJ-1971);
  description; metadata (caregiver, module count, last updated).
- **Sessions overview:** total (from copied sessions) + `Done/In Progress/Scheduled/Pending
  Scheduling` = 0; draft ⇒ all `Not Scheduled`. Progress timeline bar at `0% done`.
- Controls row: module search, `Program Actions` (JJ-2027), `Schedule Requests` (JJ-1994),
  `New Module`, calendar icon (JJ-1995), `Program Flow` button.
- **New Module (spec'd on this ticket, 2026-07-13):** the button opens the **full-page module
  creation form** — same structure/sections/fields/tooltips/validations/rich-text/Tool Kit/
  image-crop and **save-or-leave protections as JJ-1611**, adapted to the assigned-program parent.
  On successful save, return to the program page and render the new module in the section matching
  its `Module Type` (chain vs independent). This is the **same create form as JJ-1990** — build it
  once against the shared parent and reuse (§2.3).
- **Quick filters** `All / Done / In Progress / Scheduled` with count badges; `All` exclusive,
  others multi-select; synced with a `Filter by Status` dropdown (adds `Pending Scheduling`,
  `Not Scheduled`). Empty filter → `No results found for the selected filter.`
- **Program Flow panel:** `Modules in Chain` numbered circles + `Independent Modules`; legend;
  empty texts (`No modules in the chain yet.` / `No independent modules yet.`); click circle
  scrolls to module; panel sticks to top while scrolling; selected circle thicker border.
- **Modules in Chain** rows: drag handle, order #, title, session-count badge, status badge
  (`Not Scheduled`), three-dot, expand. Expanded: description + divider + session rows
  (session #, Hub Session Type, name, `Unassigned`, `Not Scheduled`).
- **Independent Modules** section: same row structure, no chain ordering.
- Drag/drop reorder within chain and **between** chain↔independent (re-sequences; updates
  Program Flow). Reuse `hub-module-sortable` extended for cross-list moves.
- Row action menus: chain → `Make Independent / Details / Edit / Delete`; independent →
  `Move to Chain / Details / Edit / Delete` (behaviour in JJ-1972; here entry points only).

### JJ-1971 — Edit Program + History
- **Edit Program modal:** label `Program Overview`, title `Edit Program`. Fields:
  `Program Template` (disabled, shows source), `Caregiver` (editable, eligible list, required,
  tooltip), `Program Title` (editable, required, dup validation on Save), `Description`
  (300-char), `Client` (disabled). `Cancel` / `Save`.
- **Leave without saving (added 2026-07-13):** on `Cancel` or any dirty-exit (navigate to another
  page/tab, browser Back) **after edits**, show the `Leave without saving?` confirmation pop-up —
  body `Are you sure you want to leave without saving your changes? Any edits you've made so far
  will be lost.`, actions `No, I don't want to leave` / `Yes, leave`. `Yes, leave` discards + exits;
  `No`/close stays and preserves input. **No edits ⇒ exit immediately, no pop-up.** Reuse the
  `coaching-hub-unsaved-changes` Stimulus controller (§7) — same M2 rule.
- **History:** reuse the existing system history pattern (PaperTrail — same approach as template
  `#history` in Milestone 2.3). Include draft-relevant events: caregiver/title/description
  changed; module created/edited/deleted/position-changed/chain↔independent. Reuse the existing
  history modal partial (`grep app/views for the shared history/change-log partial`).

### JJ-1972 — Module actions (move / details / edit / delete)
- **Three-dot menu (confirmed set):** `Edit` · `Delete` · **`Move to Chain` _or_ `Make
  Independent`** — the move option is contextual (chain module shows *Make Independent*,
  independent module shows *Move to Chain*). Same set on the module row menu and the details-modal
  three-dot.
- **Make Independent / Move to Chain:** move module between sections, append to end of
  destination, re-sequence source chain, reflect in Program Flow. `#move` member route.
- **Details modal:** same structure as template module details (JJ-1610 equivalent) + a
  **Dependencies** section computed from chain position (Depends on / Blocks; first=Blocks only,
  last=Depends only, independent = "no dependencies…"). Modal three-dot: `Edit / Delete /
  Make Independent|Move to Chain`.
- **Edit Module full page:** reuse the template module edit form (JJ-1611/1615 equivalent)
  prefilled; adds `Module Type` dropdown (`Part of Chain` / `Independent`) editable in Draft.
  Title unique within program (`A module with this title already exists`). **Save → return to the
  program page + a success `Module Saved` toast auto-dismissed after 2 s. No success confirmation
  modal — the old *Module saved* pop-up is removed (design update above).**
- **Leave without saving (explicit on this ticket, 2026-07-13 — same M2 rule):** clicking `Cancel`
  **while editing a module** — and any dirty-exit (another tab/page, browser Back) — shows the
  `Leave without saving?` modal: body `Are you sure you want to leave without saving your changes?
  Any edits you've made so far will be lost.`, actions `No, I don't want to leave` / `Yes, leave`.
  Stay ⇒ keep page + preserve edits; confirm ⇒ discard + exit. No edits ⇒ leave with no modal.
  (This is a **separate** pop-up from the removed *Module saved* success modal.) Page three-dot →
  `Delete` → `Delete module?` confirm.
- **Delete confirmation:** `Delete module?` / `Are you sure… recover your data.` /
  `No, I don't want to delete` + `Yes, delete` → delete + re-sequence + update Program Flow.

### JJ-1990 — From-scratch program + first module
- Same page as JJ-1970 but **empty**: 0 modules/sessions, `0% done`, both sections show empty
  text, Program Flow empty with legend still shown.
- `New Module` → full-page `Create New Module` (breadcrumb `… / Program / Create New Module`).
  Reuse the template module create form (JJ-1611 equivalent) with all 7 sections, tooltips
  (copy verbatim from AC), rich text (300-char), Tool Kit (file **or** link, crop modal
  `Crop Image` / `Drag to reposition image:` / Cancel+Apply), grouped Hub Session Type select
  (`Hub Session Types from template` / `Other Hub Session Types` → Coaching/Training/Group).
- `Module Type` dropdown with the long info tooltip; new chain modules append to chain end,
  independent to independent end. Dup title `This module title already exists`. **Save → success
  `Module Saved` toast auto-dismissed after 2 s (no confirmation modal — the old *Module saved*
  pop-up is removed, design update above).**
- **Leave-without-saving pop-up — rule REVISED (JJ-1990):** the trigger/copy for this modal was
  updated in the ticket. Do **not** assume the M2.3 behaviour — read the revised rule from the
  updated JJ-1990 ticket + Figma and mirror it here (and in JJ-1972, which shares the form).

### JJ-2027 — Program Actions dropdown + Mission Activity modal
- `Program Actions` (beside `Schedule Requests`) → dropdown `View Missions`.
- **Mission Activity modal:** caregiver label, title `Mission Activity`, program subtitle, close,
  internal scroll. Quick filters `All / Completed / In Progress / Need Support / Not Started`.
  Summary cards `Total Missions / Completed / In Progress`. List **grouped by module**: mission #,
  title, status badge, description, last-updated (= latest module edit date). Draft ⇒ only
  `Not Started` populated; other filters show `There are no missions in this status yet`.

### JJ-1994 — Schedule Requests + Session Configuration
- `Schedule Requests` pop-up, tabs `Requests` / `Session Configuration`, `X` close, available in
  any status.
- **Requests tab:** empty area + **disabled** `New Request` (real flow = JJ-2050).
- **Warning banner** `You haven't completed the session configuration yet.` while any used Hub
  Session Type lacks a completed config.
- **Session Configuration — View Mode:** `General Setup` + three-dot (`Edit`); one box per used
  Hub Session Type showing Clinical Team `Primary Role` / `Secondary roles` / `Recurrence`.
- **Edit Mode:** `Back to General Setup`, `Cancel`, `Save`; per-box fields — `Primary Role`
  (required single-select from `account.organization_roles`), `Secondary roles` (multi-select
  from the same roles, excludes primary), `Recurrence` (numeric ≤9 + `Per Week`/`Per Month`,
  required). Validation `Required field`. **Estimated schedule helper** (simple vs mixed-cadence
  messages, updates live). Leave-without-saving: `Back to General Setup` w/ edits → warning modal;
  `Cancel` → straight to View Mode; no edits → no modal.
- Boxes are derived from the live set of used session types (add/remove as modules change).

### JJ-1995 — Calendar view
- Calendar icon (beside `Program Flow`) → `Program Sessions` modal, helper text, `X` close.
- Controls: prev/next, `Today`, current range label, `Month`/`Week` toggle, today highlighted.
- **Month:** Sun–Sat grid for selected month; Draft ⇒ no meetings.
- **Week:** selected week Sun–Sat; each empty day shows `No meetings`.
- Empty-only; no meeting cards/details (deferred). Prefer a Stimulus-driven client-side calendar
  (no server round-trips) since there is no data yet.

---

## 7. Shared frontend (Stimulus)

| Controller | Purpose | New/Reuse |
|-----------|---------|-----------|
| `hub-caregiver-group` | expand/collapse caregiver groups (JJ-1968) | New |
| `coaching-hub-unsaved-changes` | dirty detection + leave modal | Reuse (M2.3) |
| `hub-module-section-nav` | left-nav scrollspy in module form | Reuse |
| `hub-char-counter` | 0/300 counters | Reuse |
| `hub-module-sortable` | drag reorder **+ cross-list chain↔independent** | Extend |
| `hub-program-flow` | sticky panel + scroll-to-module + selected border | New |
| `hub-quick-filters` | All-exclusive/multi-select sync w/ dropdown | New |
| `hub-assign-modal` | tab switch + discard-on-switch + title prefill/-copy | New |
| `hub-session-config` | edit/view toggle + estimated-schedule helper | New |
| `hub-program-calendar` | month/week render + nav (empty) | New |
| `hub-toast` | 2s auto-dismiss `Module Saved` success toast (replaces the removed pop-up on 3.5/3.6; reuse for Templates if §11.7 confirms) | New or reuse existing flash |

Remember the **assets gotcha**: after editing JS/CSS run both `yarn build` and `yarn build:css`
inside the container (Tailwind changes need the CSS build).

---

## 8. Internationalization

All new strings → `config/locales/*.yml` (base `<locale>.yml` or the relevant per-feature
`<feature>.<locale>.yml`) **in all five locales** (en/pt/es/**fr/ko**) — a missing key in any
locale is a user-visible bug. **Update (2026-07-13):** `fr` and `ko` were added to
`available_locales` (via the cycle branch); the JJ-1968/1969/1970 keys now live under
`coaching_hub.client.*` in `en/pt/es/fr/ko.yml`. Native
(`+native`) variants are **out of scope** unless a phone design is provided; these are
desktop/back-office clinical screens.

---

## 9. Testing (Minitest)

- **Models:** `HubAssignedProgram` (title uniqueness per client, caregiver contact required,
  status default draft, modules_count cache); `HubAssignedProgramModule` (title unique per
  program, module_type, chain re-sequencing, cascade destroy of children); session-configuration
  model.
- **Services:** `AssignProgramService` deep-copy (modules, all children, rich-text bodies,
  ActiveStorage blobs referenced not re-uploaded, `-copy` suffix, transaction rollback);
  from-scratch creates empty draft.
- **Policies:** coaching_hub read/write × client access; tenant isolation.
- **Controllers:** assign success/failure + both tabs + dup title + caregiver required; program
  show (draft zero-states); module create/edit/delete/reorder/move; edit-overview; history;
  missions modal; session config save + missing-config warning; calendar empty render.
- **CI gates:** Brakeman + StandardRB + erblint + tests — run all four locally before pushing.

---

## 10. Implementation order (dependency graph)

```
JJ-1968 (tab + entry shell + empty state)
   │
   ├─ data model: hub_assigned_programs (+ modules + children) migrations & models
   │
JJ-1969 (assign modal + AssignProgramService) ──► lights up JJ-1968 cards
   │
JJ-1970 (assigned program page, from-template draft)   ◄─ biggest ticket
   ├─ JJ-1990 (from-scratch empty + first module create)   [shares the page + module form]
   ├─ JJ-1972 (module move/details/edit/delete)            [shares the module form]
   ├─ JJ-1971 (edit program + history)
   ├─ JJ-2027 (program actions + mission activity)
   ├─ JJ-1994 (schedule requests + session config)
   └─ JJ-1995 (calendar empty view)
```

Suggested sequence: **1968 shell → data model → 1969 → 1970 → 1990 → 1972 → 1971 → 2027 →
1994 → 1995.** 1970/1990/1972 should be built together (shared page + module form); the last
four (1971/2027/1994/1995) are largely independent modal/panel features hanging off the 1970 page.

---

## 11. Open questions / risks

### ✅ 11.1 Caregiver toggle — RESOLVED
The eligible-caregiver source is **`ClientContact`** (table `client_contacts`), the canonical
current contact model (account-scoped, `has_paper_trail`). It has an indexed **`is_caregiver`**
boolean = the "Caregiver toggle." Use the existing scope `ClientContact.caregivers`
(`where(is_caregiver: true)`) via the client helper **`client.caregiver_contacts`**.
`ClientCaregiver` (`caregivers`) and `AdditionalContact` (`additional_contacts`) are **legacy**
tables being consolidated into `ClientContact` (note the `legacy_caregiver_id` /
`legacy_additional_contact_id` columns). ➜ FK on `hub_assigned_programs` is `client_contact_id`.

### ✅ 11.2 Child-table strategy — DECIDED: mirror tables
Four `hub_assigned_module_*` tables parallel the template children (see §3.1), keeping the shipped
template side untouched. Shared behaviour goes in a `HubModuleContent` concern mixed into both
sides to avoid true duplication. (Polymorphic children rejected: too much migration risk on live
PHI tables for a DRY win.)

### ✅ 11.3 Organization Rules roles — RESOLVED
JJ-1994 Primary/Secondary Role dropdowns source from **`account.organization_roles`**
(model `OrganizationRole`; `account has_many :organization_roles`, seeded via
`seed_default_organization_roles`, managed at `resources :organization_roles`). Use the existing
`.ordered` scope (`COALESCE(position, …), name`). The model has **no** active/enabled/archived
flag — no filtering needed, all roles are selectable.

### ✅ 11.4 Status enum — CONFIRMED against Milestone 4 / 11 tickets
Verified against the actual status-lifecycle stories:
- **Spec-backed now:** `draft` and `active` only. **JJ-2036 (4.1 Activate)** defines the sole
  transition **`Draft → Active`** — one-way (no return to Draft; Active shows no further options
  "in this version"). **JJ-2043 (4.2 Program Activity)** records only `Draft → Active` and
  explicitly defers archive/inactive/other types.
- **Later, not yet detailed:** `inactive` / `archived` come in **Milestone 11 "Program
  Inactivation / Archive"** (tickets exist, not delivered).
- **Speculative:** `completed` appears only in JJ-1968's exclusion list — **no story defines it**;
  may be renamed/dropped.

**Decision:** use a **plain `string` column** (default `draft`), not a rigid Postgres enum, so
M11 can add `inactive`/`archived` as a zero-cost change. Model-level: validate inclusion in a Ruby
constant `STATUSES = %w[draft active]` this milestone; extend the constant when M11 lands. Do **not**
hard-commit `completed` until a story defines it.

### ✅ 11.5 `+native` — RESOLVED: desktop-only
Only 11/105 client templates ship `+native` variants, and all are **session-execution** flows
(`index`, `show`, `session_dashboard`, `session_notes`, `sessions/show` + data-collection /
fidelity / session-notes boards). Every **management/config tab** — `treatment_plan`, `reports`,
`data_collection`, `ai_summary`, assessments, documents, coaching_observations — is desktop-only.
Coaching Hub belongs to that group ⇒ **no `+native` variants**. Note: the native profile uses its
own `show.html+native.erb` layout, so the new desktop `_client_navbar` tab won't leak into the
native nav; no extra gating needed.

### ✅ 11.6 Figma detail frames — RESOLVED (and ticket links corrected)
Pulled every ticket's Figma reference from Linear and resolved the nodes. Two corrections to the
original assumption:

1. **It's one file, not two.** All 9 tickets use file key **`FKPsWVyoifJWXUEay4eA1T`**. The URL slug
   differs (`Coaching-Hub-` vs `Coaching-Hub-V1-`) but the key — the only thing that matters — is
   identical. There is no sibling file.
2. **The ticket-linked nodes are section-title banners, not screens.** `get_metadata` on each:

   | Ticket(s) | Linked node | What the node actually is |
   |-----------|-------------|---------------------------|
   | JJ-1969, 1970, 1972, 1990, 2027, 1994, 1995 | `2107-29070` | 9831×610 banner **"V1- Milestone 4: Scheduling Request"** — *wrong milestone*, and only a heading |
   | JJ-1971 | `2205-27097` | 9831×610 banner **"V1- Milestone 3: Client Program Setup"** — right milestone, still only a heading |
   | JJ-1968 | *(no link)* | — |

   `get_design_context` on either returns a ~96px heading, **not a screen** (same trap as node
   `590:1950` earlier). Do **not** implement from the node in the ticket.

**Confirmed usable screen frames:** only JJ-1968's four — `482:12279`, `484:12572`, `578:19672`,
`2087:29338` (found by drilling into the canvas, not from the ticket link).

### ⏳ 11.7 "Module saved" pop-up → toast also affects the shipped Templates side (M2.3) — PENDING
Rafaela's 3.5/3.6 update removes the blocking **"Module saved"** confirmation pop-up in favour of a
2 s success toast. The **already-shipped Templates** module editor (M2.3,
`CoachingHub::ProgramTemplateModulesController`) still uses the **old pop-up**, so keeping the two
sides consistent means retrofitting Templates with the same toast. **Rafaela is confirming this
scope with Claudio** — treat it as an open decision:
- **If in scope:** it's a small, separate change on the M2.3 template module save flow (swap the
  success modal for the shared `hub-toast`). Track it as its **own ticket**, not bundled into a
  Milestone-3 PR (per the "keep PRs focused" house rule).
- **Either way:** build the Milestone-3 assigned-module save (JJ-1972/1990) with the toast now; the
  Templates retrofit can follow independently once confirmed.
**Leave-without-saving — RESOLVED (2026-07-13):** the 3.3/3.4/3.5 ticket edits confirm the pop-up
is the **standard Milestone-2 `Leave without saving?` rule** (see the US-update note at the top), so
there is **no Templates back-port to do** for it — the shipped Templates editor already uses that
rule. Only the **"Module saved" → toast** retrofit above remains open.

**Build-time procedure for every other ticket:**
- Open the file at the **Milestone 3 banner `2205-27097`** (x≈187, y≈-2206); the real screens sit
  as sibling top-level frames in that band.
- Use `get_screenshot` to visually locate the specific screen/modal, grab **that frame's own node
  id**, then `get_design_context` on it.
- **Never** `get_metadata`/`get_design_context` on the page root (`0:1`) — the dump is ~970k chars
  and blows the token limit. Always work one screen node at a time.

---

## 12. File map (indicative)

```
db/migrate/            *_create_hub_assigned_programs.rb, *_modules.rb, *_agenda_items.rb,
                       *_missions.rb, *_toolkit_items.rb, *_hub_sessions.rb,
                       *_create_hub_program_session_configurations.rb
app/models/            hub_assigned_program.rb, hub_assigned_program_module.rb,
                       hub_assigned_module_{agenda_item,mission,toolkit_item,hub_session}.rb,
                       hub_program_session_configuration.rb
app/policies/          hub_assigned_program_policy.rb, hub_assigned_program_module_policy.rb
app/controllers/clients/coaching_hub_controller.rb
app/controllers/clients/coaching_hub/programs_controller.rb
app/controllers/clients/coaching_hub/program_modules_controller.rb
app/services/coaching_hub/assign_program_service.rb
app/views/clients/coaching_hub/                 show + _caregiver_group + _program_card + _empty
app/views/clients/coaching_hub/programs/        show, _header, _sessions_overview, _program_flow,
                                                _assign_modal, _edit_overview_modal, _history_modal,
                                                _missions_modal, _schedule_requests, _session_config,
                                                _calendar_modal, modules/{new,edit,show,_form,_row,...}
app/javascript/controllers/                     (see §7)
config/locales/{en,pt,es,fr,ko}.yml   # keys under coaching_hub.client.* (base files)
test/…                                          (see §9)
```

---

## 13. Effort estimate (days)

Assumes **one full-stack dev already fluent in this codebase**; each ticket's number
includes its own model/controller/view/Stimulus/i18n/tests + PR cycle. The **data-model
foundation** is broken out because §10 places it as a discrete slice between JJ-1968 and
JJ-1969.

| # | Ticket | Days | What drives the estimate |
|---|--------|:----:|--------------------------|
| 1 | **JJ-1968** tab + entry page | **1** | Navbar tab, policy/helper, `show`, caregiver-group view, empty state, one new Stimulus (`hub-caregiver-group`). No new engine logic. |
| — | **Data-model foundation** | **2** | 7 migrations + 7 models + `HubModuleContent` concern, counter caches, validations, tenant/PaperTrail wiring. Mechanical (mirrors template side) but broad. |
| 2 | **JJ-1969** Assign modal | **2** | Modal is easy; cost is `AssignProgramService` — deep-copy of modules + all 4 child types + rich-text bodies + blob references + `-copy` logic in a transaction. |
| 3 | **JJ-1970** Assigned Program page | **4** | Biggest. Header + sessions overview + progress bar + controls + quick filters + sticky Program Flow panel + chain/independent rows with expand + **cross-list drag/drop**. Three new Stimulus controllers. |
| 4 | **JJ-1990** From-scratch + first module | **2** | Empty-state variant of the 1970 page + wiring the full 7-section module create form (reuse) to the new parent, toolkit upload/crop, grouped select. |
| 5 | **JJ-1972** Module move/details/edit/delete | **2** | Make-independent/move-to-chain + re-sequencing, details modal with computed Dependencies, full-page edit (reuse form), delete-confirm, toast. |
| 6 | **JJ-1971** Edit Program + History | **1** | Edit-overview modal + history via the existing PaperTrail modal pattern. |
| 7 | **JJ-2027** Program Actions + Mission Activity | **1** | Dropdown + read-only modal grouped by module, filters, summary cards, draft zero-states. No writes. |
| 8 | **JJ-1994** Schedule Requests + Session Config | **2** | New config model + view/edit toggle + per-box role/recurrence fields + validations + live estimated-schedule helper + missing-config warning derived from live used-type set. |
| 9 | **JJ-1995** Calendar view | **1** | Client-side Stimulus month/week grid + nav + empty states. No data model (deferred to JJ-2050). |

**Total: ~18 dev-days** (foundation counted once).

**Notes**
- These are sequential-dependency days. The foundation and JJ-1970 gate almost everything;
  the last four (JJ-1971 / 2027 / 1994 / 1995) are mutually independent modals off the 1970
  page and can be split across two devs to compress calendar time.
- Reuse is priced in (1990/1972 lean on the M2.3 template module form, §2.3). If the shared
  `_form` extraction is messier than expected, add ~1 day to JJ-1970.
- Biggest slip risks: the deep-copy service (JJ-1969) and cross-list drag/drop (JJ-1970).
- Also **not included**: the possible **Templates (M2.3) pop-up→toast retrofit** (§11.7) — if
  Claudio confirms it's in scope, add **~0.5 day** as a separate ticket; it doesn't change the
  Milestone-3 numbers above.
- Not included: Figma pixel-state QA, cross-locale (pt/es) review, code-review turnaround —
  budget a ~15–20% buffer → **~21–22 calendar-days** end-to-end for a single dev.
