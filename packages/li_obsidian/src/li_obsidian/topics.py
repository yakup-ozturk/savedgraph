"""Lightweight ontology from config/topics.yaml: topic, parent topic, aliases."""
import re
from dataclasses import dataclass, field

from li_core import config


@dataclass
class TopicIndex:
    topics: list[dict] = field(default_factory=list)

    @classmethod
    def load(cls) -> "TopicIndex":
        return cls(config.topics())

    def _lookup(self) -> dict[str, dict]:
        table = {}
        for t in self.topics:
            for key in [t["name"], *t.get("aliases", [])]:
                table[key.casefold()] = t
        return table

    def normalize(self, names: list[str]) -> list[str]:
        """Map aliases to the canonical name and remove duplicates; unknown names are kept."""
        table = self._lookup()
        result = [table[n.casefold()]["name"] if n.casefold() in table else n.strip() for n in names if n.strip()]
        return list(dict.fromkeys(result))

    def info(self, name: str) -> dict:
        return self._lookup().get(name.casefold(), {})

    def ancestors(self, name: str) -> list[str]:
        chain, seen = [], {name}
        while (parent := self.info(chain[-1] if chain else name).get("parent")) and parent not in seen:
            chain.append(parent)
            seen.add(parent)
        return chain

    def tags_for(self, topics: list[str], status: str) -> list[str]:
        """Tags of a post note: linkedin + topics incl. parent topics + status/<status>."""
        names = [n for t in topics for n in [t, *self.ancestors(t)]]
        topic_tags = [tag for n in names if (tag := self.info(n).get("tag") or topic_tag(n))]
        return list(dict.fromkeys(["linkedin", *topic_tags, f"status/{status or 'unclear'}"]))


def topic_tag(name: str) -> str:
    """Obsidian-compatible tag: lowercase, spaces -> '-', only letters/digits/-/_ (non-ASCII letters allowed)."""
    slug = re.sub(r"[^\w-]+", "-", name.casefold().replace("&", "and")).strip("-_")
    return slug if re.search(r"[^\d-]", slug) else ""
