#!/usr/bin/env bash
# Запуск SAST-анализа безопасности
# Использование: ./sast.sh

set -euo pipefail

PYTHON="orchestrator/.venv/bin/python"
EXIT_CODE=0

echo "========================================"
echo " SAST — статический анализ безопасности"
echo "========================================"

echo ""
echo "[ 1/2 ] Bandit — уязвимости в Python-коде..."
if "$PYTHON" -m bandit -r orchestrator/ \
    --exclude orchestrator/.venv \
    --skip B104,B101 -q; then
  echo "✓ Bandit: проблем не найдено"
else
  echo "✗ Bandit: найдены проблемы (см. выше)"
  EXIT_CODE=1
fi

echo ""
echo "[ 2/2 ] pip-audit — CVE в зависимостях..."
if "$PYTHON" -m pip_audit -r orchestrator/requirements.txt -q; then
  echo "✓ pip-audit: уязвимостей не найдено"
else
  echo "✗ pip-audit: найдены уязвимости (см. выше)"
  EXIT_CODE=1
fi

echo ""
echo "========================================"
if [ $EXIT_CODE -eq 0 ]; then
  echo " Результат: ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ ✓"
else
  echo " Результат: ЕСТЬ ПРОБЛЕМЫ ✗"
fi
echo "========================================"

if command -v govulncheck &>/dev/null; then
  echo ""
  echo "[ Go ] govulncheck..."
  govulncheck ./go-gateway/... || EXIT_CODE=1
else
  echo ""
  echo "[ Go ] govulncheck не установлен."
  echo "       go install golang.org/x/vuln/cmd/govulncheck@latest"
fi

exit $EXIT_CODE
