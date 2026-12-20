---
name: build-fix
description: Repairs compile, lint, typecheck, or test failures with minimal surgical diffs strictly honoring 02-tech-spec.md contracts (zero any or type-ignore). Do not use for spec redesigns.
---

# Skill: `build-fix` (`@build-error-resolver` / Builder)

Bucle quirúrgico para reparar errores de compilación, lint, tipado o tests sin alterar contratos aprobados:

1. **Aislar:** Reproducir con el comando DoD exacto de `specs/STACK.md §2.5` (lint, typecheck, test o build).
2. **Diagnosticar:** Clasificar import roto, desajuste espejo (`snake_case`/`camelCase`), nulabilidad o firma de mock.
3. **Diff Mínimo:** Corregir solo las líneas afectadas fiel a `02-tech-spec.md` (prohibido `any`, `# type: ignore`, `@ts-ignore` o fallbacks silenciosos).
4. **Re-Verificar:** Re-ejecutar hasta obtener `exit code 0`.

**Skills complementarias:** `sdd-spec-compliance-audit`, `sdd-silent-failure-audit`.
