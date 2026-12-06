from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class ReadResult:
    path: Path
    has_hidden_text: bool
    text: str = ""

    def __repr__(self) -> str:
        return (
            f"ReadResult(path={self.path.name!r}, "
            f"has_hidden_text={self.has_hidden_text})"
        )


@dataclass(frozen=True, slots=True)
class WriteResult:
    source: Path
    output: Path
    chars_written: int

    def __repr__(self) -> str:
        return (
            f"WriteResult(output={self.output.name!r}, "
            f"chars_written={self.chars_written})"
        )