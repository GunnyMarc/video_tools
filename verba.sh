#!/usr/bin/env bash
#
# verba.sh — Startup script for the Verba web application
#
# Usage:
#   ./verba.sh --start        Start the application in the background
#   ./verba.sh --stop         Gracefully stop the application
#   ./verba.sh --force-stop   Force kill the application
#   ./verba.sh --status       Show application status
#   ./verba.sh --version      Show version information
#   ./verba.sh --clear-cache  Remove venv and __pycache__ directories

set -euo pipefail

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
VERBA_VERSION="1.0.0"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${SCRIPT_DIR}/.venv"
PYTHON="${VENV_DIR}/bin/python"
PIP="${VENV_DIR}/bin/pip"
PID_FILE="${SCRIPT_DIR}/web/.verba.pid"
LOG_DIR="${SCRIPT_DIR}/web/log"
PORT=30319

# Requirement files for each app
REQ_FILES=(
    "web/requirements.txt"
    "videotr/requirements.txt"
    "audiotr/requirements.txt"
    "transtr/requirements.txt"
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
log_info()  { echo "[verba]  $*"; }
log_error() { echo "[verba]  ERROR: $*" >&2; }

get_pid() {
    if [[ -f "$PID_FILE" ]]; then
        cat "$PID_FILE"
    else
        echo ""
    fi
}

is_running() {
    local pid
    pid="$(get_pid)"
    if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
        return 0
    fi
    return 1
}

cleanup_pid() {
    rm -f "$PID_FILE"
}

# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
cmd_start() {
    if is_running; then
        log_info "Verba is already running (PID $(get_pid))."
        log_info "http://localhost:${PORT}"
        exit 0
    fi

    log_info "Starting Verba ..."

    # --- Virtual environment ---
    if [[ ! -d "$VENV_DIR" ]]; then
        log_info "Creating virtual environment ..."
        python3 -m venv "$VENV_DIR"
    fi

    if [[ ! -x "$PYTHON" ]]; then
        log_error "Python not found at ${PYTHON}"
        exit 1
    fi

    # --- Install dependencies ---
    log_info "Installing dependencies ..."
    for req in "${REQ_FILES[@]}"; do
        local req_path="${SCRIPT_DIR}/${req}"
        if [[ -f "$req_path" ]]; then
            "$PIP" install -q -r "$req_path" 2>&1 | tail -1
        else
            log_error "Missing requirements file: ${req}"
            exit 1
        fi
    done
    log_info "Dependencies installed."

    # --- Log directory ---
    mkdir -p "$LOG_DIR"

    # --- Generate log filename with timestamp ---
    local timestamp
    timestamp="$(date +%Y%m%d_%H%M%S)"
    local log_file="${LOG_DIR}/verba_${timestamp}.log"

    # --- Start the server ---
    log_info "Launching server on port ${PORT} ..."
    cd "$SCRIPT_DIR"
    nohup "$PYTHON" -m web.run > "$log_file" 2>&1 &
    local server_pid=$!

    # Wait briefly to confirm the process started
    sleep 2
    if kill -0 "$server_pid" 2>/dev/null; then
        echo "$server_pid" > "$PID_FILE"
        log_info "Verba started (PID ${server_pid})."
        log_info "URL:  http://localhost:${PORT}"
        log_info "Logs: ${log_file}"
    else
        log_error "Server failed to start. Check logs: ${log_file}"
        exit 1
    fi
}

cmd_stop() {
    if ! is_running; then
        log_info "Verba is not running."
        cleanup_pid
        exit 0
    fi

    local pid
    pid="$(get_pid)"
    log_info "Stopping Verba (PID ${pid}) ..."

    # Send SIGTERM and wait up to 10 seconds
    kill "$pid" 2>/dev/null
    local waited=0
    while kill -0 "$pid" 2>/dev/null && [[ $waited -lt 10 ]]; do
        sleep 1
        waited=$((waited + 1))
    done

    if kill -0 "$pid" 2>/dev/null; then
        log_error "Process did not stop gracefully. Use --force-stop."
        exit 1
    fi

    cleanup_pid
    log_info "Verba stopped."
}

cmd_force_stop() {
    if ! is_running; then
        log_info "Verba is not running."
        cleanup_pid
        exit 0
    fi

    local pid
    pid="$(get_pid)"
    log_info "Force stopping Verba (PID ${pid}) ..."

    kill -9 "$pid" 2>/dev/null || true

    # Also kill any child processes on the port
    lsof -ti:"$PORT" 2>/dev/null | xargs kill -9 2>/dev/null || true

    cleanup_pid
    log_info "Verba force stopped."
}

cmd_status() {
    if is_running; then
        local pid
        pid="$(get_pid)"
        log_info "Verba is running (PID ${pid})."
        log_info "URL:  http://localhost:${PORT}"

        # Show latest log file
        local latest_log
        latest_log="$(ls -t "${LOG_DIR}"/verba_*.log 2>/dev/null | head -1)"
        if [[ -n "$latest_log" ]]; then
            log_info "Logs: ${latest_log}"
        fi
    else
        log_info "Verba is not running."
        cleanup_pid
    fi
}

cmd_version() {
    echo "Verba v${VERBA_VERSION}"
    echo "  Port: ${PORT}"
    echo "  Root: ${SCRIPT_DIR}"
    if [[ -x "$PYTHON" ]]; then
        echo "  Python: $("$PYTHON" --version 2>&1)"
    else
        echo "  Python: not installed (run --start to initialize)"
    fi
}

cmd_clear_cache() {
    # Stop the app first if it's running
    if is_running; then
        log_info "Verba is running — stopping before clearing cache ..."
        cmd_stop
    fi

    local app_dirs=("videotr" "audiotr" "web" "transtr")

    # --- Remove venv ---
    if [[ -d "$VENV_DIR" ]]; then
        log_info "Removing virtual environment: ${VENV_DIR}"
        rm -rf "$VENV_DIR"
    else
        log_info "No virtual environment found."
    fi

    # --- Remove __pycache__ directories ---
    for app in "${app_dirs[@]}"; do
        local app_path="${SCRIPT_DIR}/${app}"
        if [[ -d "$app_path" ]]; then
            local count
            count="$(find "$app_path" -type d -name "__pycache__" 2>/dev/null | wc -l | tr -d ' ')"
            if [[ "$count" -gt 0 ]]; then
                find "$app_path" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
                log_info "Removed ${count} __pycache__ director(ies) from ${app}/"
            else
                log_info "No __pycache__ found in ${app}/"
            fi
        fi
    done

    log_info "Cache cleared."
}

cmd_help() {
    echo "Usage: $(basename "$0") <command>"
    echo ""
    echo "Commands:"
    echo "  --start        Start the Verba web application"
    echo "  --stop         Gracefully stop the application"
    echo "  --force-stop   Force kill the application"
    echo "  --status       Show application status"
    echo "  --version      Show version information"
    echo "  --clear-cache  Remove venv and __pycache__ directories"
    echo "  --help         Show this help message"
}

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
if [[ $# -eq 0 ]]; then
    cmd_help
    exit 0
fi

case "$1" in
    --start)       cmd_start       ;;
    --stop)        cmd_stop        ;;
    --force-stop)  cmd_force_stop  ;;
    --status)      cmd_status      ;;
    --version)     cmd_version     ;;
    --clear-cache) cmd_clear_cache ;;
    --help|-h)     cmd_help        ;;
    *)
        log_error "Unknown command: $1"
        cmd_help
        exit 1
        ;;
esac
