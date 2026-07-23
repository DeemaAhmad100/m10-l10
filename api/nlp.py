from .models import Entity


def load_pipeline():
    import spacy
    return spacy.load("en_core_web_sm")


def extract_entities(nlp, text: str):

    doc = nlp(text)

    entities = []

    for ent in doc.ents:
        entities.append(
            Entity(
                text=ent.text,
                label=ent.label_,
                start=ent.start_char,
                end=ent.end_char
            )
        )

    entities.sort(key=lambda x: x.start)

    return entities