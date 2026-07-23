"""
Wraps the vendored W9B deterministic NL→Cypher mapper.
"""

from .w9b_mapper.mapper import map_question
from .w9b_mapper.errors import UnsupportedQueryError


def wrap_kg_query(question: str):
    """
    Convert a natural-language question into a Cypher query.

    Returns:
        (cypher, params)

    Raises:
        UnsupportedQueryError
    """
    return map_question(question)