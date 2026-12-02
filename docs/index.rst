Mars Rover Documentation
========================

The Mars Rover kata as a small microservice system: a player defines a plateau,
deploys rovers and sends them ``L``, ``R`` and ``M`` commands. Moves that would
leave the plateau or hit another rover are rejected, every step is recorded,
and the whole mission can be replayed step by step in the browser.

The system runs as one Docker container: nginx serves the React application and
routes the API to three FastAPI services (Mission, Command, Simulation).

.. toctree::
   :maxdepth: 1
   :caption: Overview:

   overview

.. toctree::
   :maxdepth: 1
   :caption: Architecture:

   architecture/01-introduction-and-goals
   architecture/02-constraints
   architecture/03-context-and-scope
   architecture/04-solution-strategy
   architecture/05-building-block-view
   architecture/06-runtime-view
   architecture/07-deployment-view
   architecture/08-cross-cutting-concepts
   architecture/09-architecture-decisions
   architecture/10-quality-requirements
   architecture/11-risks-and-technical-debts
   architecture/12-glossary

.. toctree::
   :maxdepth: 1
   :caption: User Stories:

   user-stories/README
   user-stories/mission
   user-stories/command
   user-stories/simulation

Indices and tables
==================

* :ref:`genindex`
* :ref:`search`
