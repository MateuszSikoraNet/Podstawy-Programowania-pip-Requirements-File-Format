from pathlib import Path

import pytest
from packaging.requirements import InvalidRequirement, Requirement
from packaging.utils import canonicalize_name
from packaging.version import Version

REQUIREMENTS_FILE = Path(__file__).resolve().parent.parent / "requirements.txt"


def _strip_comment(line: str) -> str:
    if line.lstrip().startswith("#"):
        return ""
    for sep in (" #", "\t#"):
        if sep in line:
            line = line.split(sep, 1)[0]
    return line.strip()


def load_requirements() -> dict[str, Requirement]:
    requirements: dict[str, Requirement] = {}
    for number, raw in enumerate(REQUIREMENTS_FILE.read_text(encoding="utf-8").splitlines(), 1):
        line = _strip_comment(raw)
        if not line:
            continue
        try:
            req = Requirement(line)
        except InvalidRequirement as exc:
            pytest.fail(f"Line {number} is not valid according to PEP 508/440: {raw!r}\n{exc}")
        name = canonicalize_name(req.name)
        assert name not in requirements, f"Package {req.name!r} is listed more than once (line {number})."
        requirements[name] = req
    return requirements


def get(package: str) -> Requirement:
    reqs = load_requirements()
    name = canonicalize_name(package)
    assert name in reqs, f"Package {package!r} is missing from requirements.txt - add it."
    return reqs[name]


def single_spec(package: str):
    specs = list(get(package).specifier)
    assert len(specs) == 1, (
        f"{package}: expected exactly one version specifier, got {len(specs)}: "
        f"{', '.join(map(str, specs)) or '(none)'}"
    )
    return specs[0]


def test_file_exists():
    assert REQUIREMENTS_FILE.is_file(), "requirements.txt is missing from the repository root."


def test_01_requests_no_operator():
    req = get("requests")
    assert len(req.specifier) == 0, f"requests must have no version specifier, got: {req}"


@pytest.mark.parametrize(
    ("number", "package", "operator", "meaning"),
    [
        (2, "pydantic", "==", "exactly this version"),
        (3, "numpy", "!=", "any version except this one"),
        (4, "pandas", "<=", "this version or older"),
        (5, "rich", ">=", "this version or newer"),
        (6, "click", "<", "older than this version"),
        (7, "PyYAML", ">", "newer than this version"),
        (8, "Jinja2", "~=", "compatible release"),
        (9, "python-dateutil", "===", "arbitrary equality"),
    ],
)
def test_single_operator(number, package, operator, meaning):
    spec = single_spec(package)
    assert spec.operator == operator, (
        f"#{number} {package}: expected operator {operator!r} ({meaning}), got {str(spec)!r}"
    )
    assert not spec.version.endswith(".*"), (
        f"#{number} {package}: do not use the '.*' wildcard here - it has its own task (#10)."
    )


def test_10_tabulate_wildcard():
    spec = single_spec("tabulate")
    assert spec.operator == "==" and spec.version.endswith(".*"), (
        f"tabulate: expected the '.*' wildcard, e.g. 'tabulate==0.9.*', got {str(spec)!r}"
    )


def test_11_colorama_comma():
    specs = list(get("colorama").specifier)
    assert len(specs) >= 2, (
        f"colorama: combine at least two specifiers with a comma, e.g. 'colorama>=0.4,<1', "
        f"got {', '.join(map(str, specs)) or '(none)'}"
    )


def test_compatible_release_needs_two_segments():
    spec = single_spec("Jinja2")
    assert len(spec.version.split(".")) >= 2, f"Jinja2: '~=' requires at least two version segments, got {str(spec)!r}"


def test_colorama_range_is_not_empty():
    specs = get("colorama").specifier
    lowers = [Version(s.version) for s in specs if s.operator in (">", ">=")]
    uppers = [Version(s.version) for s in specs if s.operator in ("<", "<=")]
    if lowers and uppers:
        assert max(lowers) < min(uppers), f"colorama: the range {specs} excludes every version."


def test_exactly_eleven_packages():
    reqs = load_requirements()
    assert len(reqs) == 11, f"Expected 11 packages, got {len(reqs)}: {sorted(reqs)}"


def _version(package: str) -> Version:
    return Version(single_spec(package).version.removesuffix(".*"))


def test_02_pydantic_is_v2_with_python_314_wheels():
    v = _version("pydantic")
    assert v.major == 2, f"pydantic: must be 2.x (the code uses model_dump()), got {v}."
    assert v >= Version("2.12"), f"pydantic: use 2.12 or newer (Python 3.14 wheels), got {v}."


def test_03_numpy_excluded_version_is_real_line():
    v = _version("numpy")
    assert v >= Version("1.26"), f"numpy: exclude a release from the 1.26.x or 2.x line, got {v}."


def test_04_pandas_allows_python_314_wheels():
    v = _version("pandas")
    assert v >= Version("2.3.3"), f"pandas: the upper bound must be 2.3.3 or newer (Python 3.14 wheels), got {v}."


def test_05_rich_lower_bound():
    v = _version("rich")
    assert Version("13") <= v < Version("15"), f"rich: aim for the 13.x line, got {v}."


def test_06_click_below_next_major():
    v = _version("click")
    assert Version("8.1") < v <= Version("9"), f"click: stay on 8.x, e.g. 'click<9', got {v}."


def test_07_pyyaml_6_line():
    v = _version("PyYAML")
    assert v.release[:2] == (6, 0), f"PyYAML: aim for the 6.0.x line, got {v}."


def test_08_jinja2_3_1_line():
    v = _version("Jinja2")
    assert v.release[:2] == (3, 1), f"Jinja2: aim for the 3.1 line, got {v}."


def test_09_python_dateutil_exact_string():
    assert single_spec("python-dateutil").version == "2.9.0.post0", (
        "python-dateutil: === compares strings literally - use exactly 2.9.0.post0."
    )


def test_10_tabulate_0_9_line():
    assert single_spec("tabulate").version == "0.9.*", "tabulate: aim for the 0.9 line, i.e. 'tabulate==0.9.*'."


def test_11_colorama_bounds():
    specs = get("colorama").specifier
    assert specs.contains("0.4.6"), f"colorama: 0.4.6 (just_fix_windows_console()) must be allowed by {specs}."
    assert not specs.contains("0.4.5"), f"colorama: versions below 0.4.6 must be excluded by {specs}."
    assert not specs.contains("1.0"), f"colorama: versions 1.0 and above must be excluded by {specs}."
