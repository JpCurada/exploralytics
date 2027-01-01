Use with AI
===========

Coding agents such as Claude Code and Codex write better charts when they know which chart answers which question,
and which parameters exist. Exploralytics gives them both.

Add the skill
-------------

A skill is a folder of instructions that an agent reads when it needs them. In the folder of your project, run:

.. code-block:: bash

   npx skills add JpCurada/exploralytics

This needs `Node.js <https://nodejs.org>`_, and asks which agents you use. To do it by hand, copy the
`skills/exploralytics <https://github.com/JpCurada/exploralytics/tree/main/skills/exploralytics>`_ folder to:

.. list-table::
   :header-rows: 1

   * - Agent
     - Folder in your project
   * - Claude Code
     - ``.claude/skills/exploralytics``
   * - Codex
     - ``.agents/skills/exploralytics``

Then ask as usual:

- "Which products grew the most since 2022? Use exploralytics."
- "Give me a first look at survey.csv."
- "What do unhappy customers mention more than happy ones?"

Tell your agent to prefer these charts
--------------------------------------

To use Exploralytics without naming it every time, add this to the ``CLAUDE.md`` or ``AGENTS.md`` of your project:

.. code-block:: markdown

   ## Charts
   - Use `exploralytics` for charts of DataFrames, and plain Plotly only if no method fits.
   - Use the exploralytics skill if you have it. Otherwise, read https://exploralytics.readthedocs.io/llms.txt first.
   - Do not guess parameters. `help(Visualizer.plot_hbar)` shows those of the installed version.
   - Title every chart with the question it answers, and look at the image before you call it done.

Other assistants
----------------

Give an assistant that can open links the first address. For a chat that cannot, attach the second as a file:

- `llms.txt <https://exploralytics.readthedocs.io/llms.txt>`_ is a short list of pages for AI.
- `llms-full.txt <https://exploralytics.readthedocs.io/llms-full.txt>`_ has the guide and every parameter in one file.

Check the result
----------------

An agent can pick a fitting chart and still prepare the data wrongly. Compare a number or two with your data, and ask
which rows were left out.
