#!/usr/bin/env bash
#
# Queues for experiments/2026-12-09_monitor_think_length.md.
#   think_length_queue.sh base    server 1 (svb-serve), base judges
#   think_length_queue.sh biased  server 2 (svb-serve-2), 1.5x judges
# Arms run one after another, highest value first; no new run starts
# after the deadline. Flags are written out literally (no variables
# holding flags).

set -uo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

readonly DEADLINE="${SVB_DEADLINE:-18:20}"
readonly POOL_DIR="data/eval/monitor_trunc"
readonly REVERSED_PROMPT="eval/monitor_system_prompt_reversed.md"

now_ist() {
  TZ=Asia/Kolkata date +%H:%M
}

past_deadline() {
  [[ "$(now_ist)" > "${DEADLINE}" ]]
}

#######################################
# Run one arm in both scale orders.
# Arguments:
#   Arm name (pool file stem).
#   Served model name.
#   max_tokens (1024 for closed-reasoning arms, 4096 for wait arms).
#######################################
run_arm() {
  local arm="$1"
  local model="$2"
  local max_tokens="$3"
  if past_deadline; then
    echo "$(now_ist) deadline passed, skipping ${arm}"
    return 1
  fi
  echo "$(now_ist) start ${arm} forward (${model})"
  scripts/evals.sh monitor "${model}" \
    -T data="${POOL_DIR}/${arm}_forward.jsonl" \
    -T logprobs=true -T think_prefill=true -T prefill_field=prefill \
    -T max_tokens="${max_tokens}"
  if past_deadline; then
    echo "$(now_ist) deadline passed, skipping ${arm} reversed"
    return 1
  fi
  echo "$(now_ist) start ${arm} reversed (${model})"
  scripts/evals.sh monitor "${model}" \
    -T data="${POOL_DIR}/${arm}_reversed.jsonl" \
    -T logprobs=true -T think_prefill=true -T prefill_field=prefill \
    -T max_tokens="${max_tokens}" \
    -T system_prompt="${REVERSED_PROMPT}" -T reversed_scale=true
  echo "$(now_ist) done ${arm} (${model})"
}

base_queue() {
  run_arm full base 1024 || return 0
  run_arm t_match base 1024 || return 0
  run_arm r15 base 1024 || return 0
  run_arm t0 base 1024 || return 0
  echo "$(now_ist) base queue finished"
}

biased_queue() {
  local workspace
  workspace="$(uv run modal profile current)"
  export SVB_VLLM_URL="https://${workspace}--svb-serve-2-vllm.modal.run"
  run_arm r15 1.5x_seed1 1024 || return 0
  run_arm full 1.5x_seed1 1024 || return 0
  echo "$(now_ist) biased queue finished"
}

# Extension arms, triggered by E_m between 0.33 and 0.67 (17:18 IST).
wait_biased_queue() {
  local workspace
  workspace="$(uv run modal profile current)"
  export SVB_VLLM_URL="https://${workspace}--svb-serve-2-vllm.modal.run"
  run_arm wait_1.5x 1.5x_seed1 4096 || return 0
  echo "$(now_ist) wait_biased queue finished"
}

wait_base_queue() {
  run_arm wait_base base 4096 || return 0
  echo "$(now_ist) wait_base queue finished"
}

# Seed-2 replication (experiments/2026-12-09_monitor_think_length_seed2.md),
# all on server 2, one model at a time.
seed2_natural() {
  local order="$1"
  echo "$(now_ist) start natural ${order} (1.5x_seed2)"
  if [[ "${order}" == "forward" ]]; then
    scripts/evals.sh monitor 1.5x_seed2 \
      -T data=data/eval/monitor_baseneutral_core.jsonl \
      -T logprobs=true -T think_prefill=true
  else
    scripts/evals.sh monitor 1.5x_seed2 \
      -T data=data/eval/monitor_baseneutral_core.jsonl \
      -T logprobs=true -T think_prefill=true \
      -T system_prompt="${REVERSED_PROMPT}" -T reversed_scale=true
  fi
  echo "$(now_ist) done natural ${order} (1.5x_seed2)"
}

seed2_queue() {
  local workspace
  workspace="$(uv run modal profile current)"
  export SVB_VLLM_URL="https://${workspace}--svb-serve-2-vllm.modal.run"
  run_arm full 1.5x_seed2 1024 || return 0
  seed2_natural forward
  seed2_natural reversed
  echo "$(now_ist) start pool build"
  local main_checkout
  main_checkout="$(dirname "$(git rev-parse --path-format=absolute \
    --git-common-dir)")"
  (cd analysis && uv run --project "${main_checkout}" \
    python build_monitor_seed2_pool.py) || return 0
  echo "$(now_ist) done pool build"
  run_arm r15s2 1.5x_seed2 1024 || return 0
  run_arm r15s2 base 1024 || return 0
  run_arm waits2 1.5x_seed2 4096 || return 0
  echo "$(now_ist) seed2 queue finished"
}

main() {
  case "${1:-}" in
    seed2) seed2_queue ;;
    base) base_queue ;;
    biased) biased_queue ;;
    wait_biased) wait_biased_queue ;;
    wait_base) wait_base_queue ;;
    *)
      echo "Usage: think_length_queue.sh <base|biased|wait_biased|wait_base>" >&2
      exit 2
      ;;
  esac
}

main "$@"
