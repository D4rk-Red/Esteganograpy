import zipfile
from pathlib import Path

from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.exceptions import PackageNotFoundError
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from lxml import etree

from core.exceptions import CorruptedFileError
from handlers.base import BaseHandler, decode_payload, encode_payload

NAMESPACE = "urn:stegano:payload:1"
ROOT_TAG = f"{{{NAMESPACE}}}stegano"
PART_NAME = "/customXml/stegano.xml"
CONTENT_TYPE = "application/xml"

_PARSER = etree.XMLParser(
    resolve_entities=False,
    no_network=True,
    load_dtd=False,
    huge_tree=False,
)


class DocxHandler(BaseHandler):
    extensions = frozenset({".docx"})

    def read(self, path: Path) -> bytes | None:
        document = self._open(path)
        for _, part in self._payload_parts(document.part):
            value = self._extract(part.blob)
            if value is not None:
                return decode_payload(value)
        return None

    def write(self, source: Path, destination: Path, payload: bytes) -> None:
        document = self._open(source)
        main_part = document.part

        for rel_id, _ in self._payload_parts(main_part):
            main_part.drop_rel(rel_id)

        part = Part(
            PackURI(PART_NAME),
            CONTENT_TYPE,
            self._build_xml(payload),
            main_part.package,
        )
        main_part.relate_to(part, RT.CUSTOM_XML)
        document.save(str(destination))

    @staticmethod
    def _open(path: Path):
        try:
            return Document(str(path))
        except (PackageNotFoundError, zipfile.BadZipFile, KeyError) as exc:
            raise CorruptedFileError("El DOCX esta danado o no es valido") from exc

    @staticmethod
    def _payload_parts(main_part) -> list[tuple[str, Part]]:
        found = []
        for rel_id, rel in main_part.rels.items():
            if rel.is_external or rel.reltype != RT.CUSTOM_XML:
                continue
            part = rel.target_part
            if DocxHandler._extract(part.blob) is not None:
                found.append((rel_id, part))
        return found

    @staticmethod
    def _extract(blob: bytes) -> str | None:
        try:
            root = etree.fromstring(blob, parser=_PARSER)
        except etree.XMLSyntaxError:
            return None
        if root.tag != ROOT_TAG or not root.text:
            return None
        return root.text

    @staticmethod
    def _build_xml(payload: bytes) -> bytes:
        root = etree.Element(ROOT_TAG, nsmap={None: NAMESPACE})
        root.text = encode_payload(payload)
        return etree.tostring(
            root, xml_declaration=True, encoding="UTF-8", standalone=True
        )