"""prompting.json and templates.json."""

from .shapes import missing_text, records, text_list, unique


def check_prompting(prompting):
    if not isinstance(prompting, dict):
        return ["prompting.json must be an object"]
    errors = []
    domains = prompting.get("verificationDomains")
    if not isinstance(domains, dict) or not domains:
        errors.append("prompting.json.verificationDomains must be a non-empty object")
        domains = {}
    for domain_id, domain in domains.items():
        where = f"prompting.json.verificationDomains.{domain_id}"
        if not isinstance(domain, dict):
            errors.append(f"{where} must be an object")
            continue
        errors += missing_text(domain, ("title", "icon"), where)
        errors += text_list(domain.get("bullets"), f"{where}.bullets")
    if not prompting.get("hygieneItems"):
        errors.append("prompting.json.hygieneItems must not be empty")
    return errors


def check_templates(templates, categories):
    entries, errors = records(templates, "templates.json")
    for i, template in entries:
        errors += missing_text(template, ("id", "title", "cat", "tag", "when", "body"), f"templates.json[{i}]")
        if template.get("cat") not in categories:
            errors.append(f"templates.json[{i}]: unknown category '{template.get('cat')}'")
    return errors + unique([str(t.get("id")) for _, t in entries], "templates.json")
