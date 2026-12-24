# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html
import os
import sys

sys.path.insert(0, os.path.abspath('../../'))

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = 'datasets18xx'
copyright = '2025, Pascal Müller'
author = 'Pascal Müller'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.napoleon',  # for Google/Numpy-style docstrings
    'sphinx_autodoc_typehints',
    'myst_parser',  # parse Markdown
    'sphinx_new_tab_link',  # open links in new tab
    'sphinx.ext.githubpages',
    'sphinx_multiversion',
]

templates_path = ['_templates']

# Render the `Attributes:` sections of docstrings as fields of the class, so
# dataclass fields are not documented twice.
napoleon_use_ivar = True
exclude_patterns = []

html_sidebars = {
    "**": [
        "sidebar/brand.html",
        "sidebar/search.html",
        "sidebar/scroll-start.html",
        "sidebar/navigation.html",
        "sidebar/versions.html",
        "sidebar/scroll-end.html"
    ]
}

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'furo'
