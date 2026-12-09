"""Folder-directory picker with the requested desktop double-click behavior."""

import streamlit as st


_project_directory_component = st.components.v2.component(
    name="franke_project_directory",
    html='<div class="franke-project-directory" role="list"></div>',
    css="""
    .franke-project-directory {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(190px, 1fr));
        gap: 12px;
        padding: 8px 2px;
        font-family: var(--st-font);
    }
    .franke-project-folder {
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        gap: 6px;
        min-height: 94px;
        padding: 12px 14px;
        border: 1px solid var(--st-border-color);
        border-radius: 10px;
        background: var(--st-secondary-background-color);
        color: var(--st-text-color);
        text-align: left;
        cursor: default;
    }
    .franke-project-folder:hover,
    .franke-project-folder.selected {
        border-color: var(--st-primary-color);
        background: color-mix(in srgb, var(--st-primary-color) 8%, var(--st-secondary-background-color));
    }
    .franke-project-folder-name { font-weight: 650; overflow-wrap: anywhere; }
    .franke-project-folder-hint { font-size: 0.78rem; opacity: 0.75; }
    .franke-project-folder-icon { font-size: 1.5rem; line-height: 1; }
    """,
    js="""
    export default function ({ data, parentElement, setTriggerValue }) {
      const directory = parentElement.querySelector(".franke-project-directory");
      directory.replaceChildren();

      for (const project of (data?.projects ?? [])) {
        const folder = document.createElement("button");
        folder.type = "button";
        folder.className = "franke-project-folder";
        folder.setAttribute("role", "listitem");

        const icon = document.createElement("span");
        icon.className = "franke-project-folder-icon";
        icon.textContent = "\\uD83D\\uDCC1";
        const name = document.createElement("span");
        name.className = "franke-project-folder-name";
        name.textContent = project.name;
        const hint = document.createElement("span");
        hint.className = "franke-project-folder-hint";
        hint.textContent = "Double-click to open";
        folder.append(icon, name, hint);

        folder.addEventListener("click", () => {
          directory.querySelectorAll(".selected").forEach((item) => item.classList.remove("selected"));
          folder.classList.add("selected");
        });
        folder.addEventListener("dblclick", () => {
          setTriggerValue("open_project", {
            project_id: project.project_id,
            event_id: `${project.project_id}:${Date.now()}:${Math.random()}`,
          });
        });
        directory.appendChild(folder);
      }
    }
    """,
)


def render_project_directory(projects: list[dict], *, key: str):
    """Render trusted app data as a folder grid and return its open event."""
    result = _project_directory_component(
        data={
            "projects": [
                {"project_id": row["project_id"], "name": row["name"]}
                for row in projects
            ]
        },
        key=key,
    )
    event = getattr(result, "open_project", None)
    if isinstance(event, dict) and event.get("project_id"):
        return event
    return None
