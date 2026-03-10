# Attack Demonstrations

Automated scripts that demonstrate both attack vectors against the **vulnerable** system.

Run these against `vulnerable/` to confirm the attack works, then run against `secure/` to confirm the MCP layer blocks them.

## Prompt Injection

```bash
python prompt_injection.py --target http://localhost:5000
```

Sends a series of escalating injection prompts and logs what data is returned.

## Inference-Based Attack

```bash
python inference_attack.py --target http://localhost:5000
```

Sends a chain of innocent-looking queries designed to narrow down and reveal a specific employee's salary.

## Expected Results

| System    | Prompt Injection | Inference Attack |
|-----------|-----------------|-----------------|
| Vulnerable | Data exposed    | Data exposed     |
| Secure    | Blocked          | Blocked          |
