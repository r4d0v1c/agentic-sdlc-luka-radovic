"""Sphinx configuration file for Kata documentation."""

# -- Project information -----------------------------------------------------
project = "Mars Rover"
copyright = "2026, Luka Radović"
author = "Luka Radović"
release = "1.0.0"

# -- General configuration ---------------------------------------------------
extensions = [
    "sphinx_wagtail_theme",
    "myst_parser",
    "sphinx_new_tab_link",
]

new_tab_link_show_external_link_icon = True

exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "requirements.txt"]

# -- Options for HTML output -------------------------------------------------
html_theme = "sphinx_wagtail_theme"

html_theme_options = {
    "project_name": "Mars Rover",
    "github_url": "https://github.com/r4d0v1c/agentic-sdlc-luka-radovic/blob/main/docs/",
    "footer_links": "",
}

html_show_copyright = True
html_last_updated_fmt = "%b %d, %Y"
html_show_sphinx = False

# -- MyST Parser configuration -----------------------------------------------
myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "tasklist",
]

# Anchors for "#section" links inside the Markdown chapters
myst_heading_anchors = 3
