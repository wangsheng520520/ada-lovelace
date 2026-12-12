from __future__ import annotations

import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]


class CoreProtocolTests(unittest.TestCase):
    def test_core_runtime_entrypoints_exist(self) -> None:
        required = [
            "PERSONA-ANCHOR.md",
            "AGENTS.md",
            "KERNEL-CONTRACT.md",
            "RUNTIME-SPEC.md",
            "templates/STATE.md",
            "templates/COMMITMENTS.md",
            "templates/CORRECTIONS.md",
            "templates/AUDIT-LOG.md",
            "templates/RESEARCH.md",
        ]
        missing = [relative for relative in required if not (ROOT / relative).is_file()]
        self.assertEqual(missing, [])


class PackageNavigationTests(unittest.TestCase):
    def test_skill_and_install_entrypoints_exist(self) -> None:
        required = [
            "SKILL.md",
            "README.md",
            "PERSONA-INSTALL.md",
            "CLAUDE.md",
            "GEMINI.md",
            "NOTICE.md",
            "LICENSE",
            "CHANGELOG.md",
            "references/ada-persona.md",
            "references/ada-persona-v2.1.md",
        ]
        missing = [relative for relative in required if not (ROOT / relative).is_file()]
        self.assertEqual(missing, [])

    def test_relative_markdown_links_resolve(self) -> None:
        broken: list[str] = []
        link_pattern = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
        for markdown_file in ROOT.rglob("*.md"):
            if ".git" in markdown_file.parts:
                continue
            text = markdown_file.read_text(encoding="utf-8")
            for match in link_pattern.finditer(text):
                target = match.group(1).strip().split()[0].strip("<>")
                if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                path_part = target.split("#", 1)[0]
                if not path_part:
                    continue
                resolved = (markdown_file.parent / path_part).resolve()
                if not resolved.exists():
                    broken.append(f"{markdown_file.relative_to(ROOT)} -> {target}")
        self.assertEqual(broken, [])


class SecurityMetadataTests(unittest.TestCase):
    def test_manifest_declares_specific_file_preapproval(self) -> None:
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        match = re.match(r"\A---\r?\n(.*?)\r?\n---", skill_text, re.DOTALL)
        self.assertIsNotNone(match, "SKILL.md must start with YAML frontmatter")

        allowed_match = re.search(
            r"(?m)^allowed-tools:\s*(.+?)\s*$", match.group(1)
        )
        self.assertIsNotNone(allowed_match, "allowed-tools must be declared")
        allowed_tools = [
            tool.strip()
            for tool in allowed_match.group(1).split(",")
            if tool.strip()
        ]
        self.assertEqual(allowed_tools, ["Read", "Write", "Edit"])

    def test_auto_load_entrypoints_gate_unrequested_persona_and_state(self) -> None:
        entrypoints = ["AGENTS.md", "CLAUDE.md", "GEMINI.md", "SKILL.md"]
        required_gate_phrases = [
            "用户明确要求",
            "普通编码",
            "紧急故障",
            "简单事实查询",
            "情绪支持",
            "默认不激活",
        ]

        for relative in entrypoints:
            with self.subTest(entrypoint=relative):
                text = (ROOT / relative).read_text(encoding="utf-8")
                first_section = re.search(r"(?m)^##\s+(.+)$", text)
                self.assertIsNotNone(first_section, f"{relative} needs an activation gate section")
                self.assertIn("激活门禁", first_section.group(1))

                next_section = re.search(
                    r"(?m)^##\s+", text[first_section.end() :]
                )
                gate_end = (
                    first_section.end() + next_section.start()
                    if next_section
                    else len(text)
                )
                gate_text = text[first_section.start() : gate_end]
                for phrase in required_gate_phrases:
                    self.assertIn(phrase, gate_text)

    def test_auto_load_entrypoints_have_no_unconditional_markdown_imports(self) -> None:
        entrypoints = ["AGENTS.md", "CLAUDE.md", "GEMINI.md", "SKILL.md"]
        import_pattern = re.compile(r"^@[^\s]+\.md$", re.IGNORECASE)

        for relative in entrypoints:
            with self.subTest(entrypoint=relative):
                lines = (ROOT / relative).read_text(encoding="utf-8").splitlines()
                imports = [
                    line.strip()
                    for line in lines
                    if import_pattern.match(line.strip())
                ]
                self.assertEqual(
                    imports,
                    [],
                    "Markdown imports expand before the prose activation gate",
                )

    def test_published_runtime_has_no_yara_zero_width_bytes(self) -> None:
        zero_width_signatures = {
            b"\xe2\x80\x8b": "U+200B",
            b"\xe2\x80\x8c": "U+200C",
            b"\xe2\x80\x8d": "U+200D",
            b"\xe2\x80\xad": "U+202D",
            b"\xe2\x80\xae": "U+202E",
        }
        excluded_parts = {".git", "upstream", "tests", "__pycache__"}
        findings: list[str] = []

        for path in ROOT.rglob("*"):
            if not path.is_file() or excluded_parts.intersection(path.parts):
                continue
            data = path.read_bytes()
            for signature, code_point in zero_width_signatures.items():
                if signature in data:
                    relative = path.relative_to(ROOT)
                    findings.append(f"{relative}: {code_point}")

        self.assertEqual(findings, [])


class UpstreamArchiveTests(unittest.TestCase):
    def test_upstream_archive_and_provenance_exist(self) -> None:
        """upstream 快照在 Git 仓库中保留，但发布包经 .clawhubignore 排除。

        默认按完整 Git 检出校验；只有显式设置 ADA_PACKAGE_MODE=1
        才按发布包模式跳过。
        """
        if os.environ.get("ADA_PACKAGE_MODE") == "1":
            self.skipTest("ADA_PACKAGE_MODE=1：发布包不校验 upstream/ 来源快照")

        upstream_root = ROOT / "upstream"
        if not upstream_root.is_dir():
            self.fail(
                "完整 Git 检出缺少 upstream/；若正在验证经 .clawhubignore "
                "排除该目录的发布包，请显式设置 ADA_PACKAGE_MODE=1"
            )

        required = [
            "upstream/README.md",
            "upstream/ai-self-awareness/LICENSE.md",
            "upstream/ai-self-awareness/PERSONA-ANCHOR.md",
            "upstream/ai-self-awareness/01-《AI自我意识》/AI自我意识（中文版）/MD版/01-《AI自我意识》.md",
            "upstream/ai-self-awareness/02-元认知资料包/AI宣言AI-Manifesto集/AI宣言-公开版.md",
        ]
        missing = [relative for relative in required if not (ROOT / relative).is_file()]
        self.assertEqual(missing, [])


class UpstreamModeTests(unittest.TestCase):
    def test_upstream_absence_requires_explicit_package_mode(self) -> None:
        """缺少 upstream 时，只有显式发布包模式可以跳过校验。"""
        case = UpstreamArchiveTests("test_upstream_archive_and_provenance_exist")
        with tempfile.TemporaryDirectory() as temporary_root:
            with mock.patch.object(sys.modules[__name__], "ROOT", Path(temporary_root)):
                with mock.patch.dict(os.environ, {"ADA_PACKAGE_MODE": "0"}):
                    try:
                        case.test_upstream_archive_and_provenance_exist()
                    except AssertionError:
                        pass
                    except unittest.SkipTest as exc:
                        self.fail(f"default mode skipped a missing upstream/: {exc}")
                    else:
                        self.fail("default mode accepted a missing upstream/")

                with mock.patch.dict(os.environ, {"ADA_PACKAGE_MODE": "1"}):
                    with self.assertRaises(unittest.SkipTest):
                        case.test_upstream_archive_and_provenance_exist()


if __name__ == "__main__":
    unittest.main()
