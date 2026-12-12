"""Conservative screening for public-only Gemini tasks. Human checks still apply."""
import re

EMAIL = re.compile(r"(?<![\w.+%-])[\w.+%-]{1,64}@(?:[\w-]{1,63}\.){1,20}[\w-]{2,63}", re.UNICODE)
IBAN = re.compile(r"\b[A-Z]{2}[0-9]{2}(?:[ \t\u00a0\u202f-]?[0-9A-Z]){11,30}\b", re.I)
SENSITIVE_PATH = re.compile(
    r"(?:^|[\s\"'/\\])(?:customers?|kunden|accounts|vault|credentials|secrets?)(?=[/\\]|$)",
    re.I,
)
SECRET = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\b(?:Bearer\s+|--api-key[=\s]+)[\w./~+=-]{8,}|"
    r"\b(?:sk[-_]|rk_live_|whsec_|gh[pousr]_|github_pat_|AIza|xox[baprs]-|"
    r"sbp_|sb_secret_|glpat-|npm_|AKIA|ASIA)[A-Za-z0-9_-]{12,}|"
    r"\beyJ[\w-]+\.eyJ[\w-]+\.[\w-]+|"
    r"""\b\w{0,80}(?:api[_-]?key|token|secret|password|passwd|passwort|credential)\w{0,80}["']?\s*[:=]\s*["']?[^\s"'<>$;,]{8,}""",
    re.I,
)
EXCLUDED_FILE = re.compile(
    r"^(?:\.env(?:$|\.)|id_(?:rsa|ed25519)|node_modules$|"
    r"\.(?:git|envrc|ssh|aws|npmrc|netrc|pypirc)$)|\.(?:kdbx|p8|p12|pem|key)$",
    re.I,
)
SENSITIVE_ENV = re.compile(
    r"TOKEN|SECRET|PASSW|API_?KEY|ACCESS_?KEY|PRIVATE_?KEY|AUTH|CREDENTIAL|DATABASE_URL|PROXY|KEYCHAIN", re.I
)


def sensitive(text):
    return any(pattern.search(text) for pattern in (EMAIL, IBAN, SENSITIVE_PATH, SECRET))


def blocked_path(path):
    normalized = str(path).replace("\\", "/")
    return bool(SENSITIVE_PATH.search(normalized) or any(
        EXCLUDED_FILE.search(part) for part in normalized.split("/")
    ))


def clean_environment(environ):
    return {key: value for key, value in environ.items()
            if not key.upper().startswith(("GIT_", "GEMINI_", "ANTIGRAVITY_", "STARTER_KIT_CODE_"))
            and key not in {"BASH_ENV", "CDPATH", "ENV", "OLDPWD", "PWD"}
            and not SENSITIVE_ENV.search(key) and not SECRET.search(value)}
