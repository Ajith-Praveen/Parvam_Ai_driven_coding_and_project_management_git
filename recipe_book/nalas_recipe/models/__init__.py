"""
Models directory for Nala's Recipe Platform.
Currently, the application uses raw PyMongo dictionaries for database interactions
in the route files, so strict Object-Document Mapper (ODM) models (like MongoEngine)
are not strictly required.

If the application grows in complexity, data classes or ODM models can be defined here
to handle schema validation and abstract the database layer.
"""
