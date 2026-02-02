"""Transtr - Video Transcription Summarizer (v1.2)

Config-driven application that summarizes video transcription files using Ollama.
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

from config_manager import (
    AVAILABLE_MODELS,
    display_config,
    ensure_conf,
    ensure_directory_config,
    ensure_instructions_file,
    get_anthropic_api_key,
    get_google_api_key,
    get_openai_api_key,
    is_anthropic_model,
    is_cloud_model,
    is_google_model,
    is_openai_model,
    prompt_model_selection,
    reconfigure,
    save_config,
)
from summarizer import summarize
from system_checks import (
    check_model_installed,
    check_python_version,
    detect_os,
    get_python_version,
)

SUPPORTED_EXTENSIONS = {".txt", ".md", ".csv", ".rtf", ".tsv"}
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def parse_args():
    parser = argparse.ArgumentParser(description="Transtr - Video Transcription Summarizer")
    parser.add_argument("--configure", "-conf", action="store_true",
                        help="Reconfigure settings in conf/transtr.conf")
    return parser.parse_args()


def main():
    args = parse_args()

    print("\n[Transtr] Starting up ...\n")

    # 1. Config bootstrap
    conf_file, config, is_new = ensure_conf(BASE_DIR)

    # Handle --configure flag
    if args.configure:
        reconfigure(conf_file, config)
        display_config(config)
        print("Exiting after reconfiguration.")
        sys.exit(0)

    # 2. OS detection
    os_type = detect_os()
    if not config.has_section("system"):
        config.add_section("system")
    config.set("system", "os", os_type)
    config.set("system", "python_version", get_python_version())
    save_config(conf_file, config)
    print(f"  Host OS: {os_type}")

    # 3. Python version check
    check_python_version()

    # 4. Model selection
    if not config.has_section("model"):
        config.add_section("model")
    model = config.get("model", "name", fallback="").strip()
    if not model or is_new or model not in AVAILABLE_MODELS:
        if model and model not in AVAILABLE_MODELS:
            print(f"  Model '{model}' is not in the supported model list.")
        model = prompt_model_selection()
        config.set("model", "name", model)
        save_config(conf_file, config)

    # 5. Check if model is available
    cloud = is_cloud_model(model)
    check_model_installed(model, is_cloud=cloud)

    # 5a. If cloud/commercial model, ensure the appropriate API key is available
    if is_anthropic_model(model):
        get_anthropic_api_key()
    elif is_openai_model(model):
        get_openai_api_key()
    elif is_google_model(model):
        get_google_api_key()

    # 6. Directory setup
    input_dir = ensure_directory_config(config, conf_file, "input_dir", "input_dir")
    stage_dir = ensure_directory_config(config, conf_file, "stage_dir", "stage_dir")
    output_dir = ensure_directory_config(config, conf_file, "output_dir", "output_dir")
    instructions_dir = ensure_directory_config(config, conf_file, "instructions_dir", "instructions_dir")
    log_dir = ensure_directory_config(config, conf_file, "log_dir", "log_dir")

    # 7. Instructions file check
    instructions_path = ensure_instructions_file(config, conf_file, instructions_dir)
    if not instructions_path:
        sys.exit(1)

    with open(instructions_path, "r", encoding="utf-8") as f:
        instructions = f.read()

    # 8. Display config
    display_config(config)

    # 9. Validate input files
    all_files = []
    unsupported = []
    for entry in sorted(os.listdir(input_dir)):
        full_path = os.path.join(input_dir, entry)
        if not os.path.isfile(full_path):
            continue
        ext = os.path.splitext(entry)[1].lower()
        if ext in SUPPORTED_EXTENSIONS:
            all_files.append(full_path)
        else:
            unsupported.append(entry)

    if unsupported:
        print("The input files must be in supported formats: .txt | .md | .csv | .rtf | .tsv")
        for name in unsupported:
            print(f"  Skipped: {name}")
        print()

    # 10. Prompt to proceed
    print("=== Transtr - Video Transcription Summarizer ===")
    print(f"  Files available to process: {len(all_files)}")
    if not all_files:
        print("  No supported files found in input_dir. Exiting.")
        sys.exit(0)

    proceed = input("\nProceed? (Y/n): ").strip()
    if proceed.lower() == "n":
        print("Exiting")
        sys.exit(0)

    # 11. Process files
    results = []
    for i, filepath in enumerate(all_files, 1):
        filename = os.path.basename(filepath)
        stem = Path(filepath).stem
        output_name = f"{stem}.md"
        output_path = os.path.join(output_dir, output_name)

        print(f"\n[{i}/{len(all_files)}] Processing: {filename}")
        print(f"  Reading file ...")

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        print(f"  Sending to model '{model}' ...")
        try:
            summary = summarize(content, instructions, model)
        except Exception as e:
            print(f"  ERROR: {e}")
            results.append({"file": filename, "status": "FAILED", "error": str(e)})
            continue

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(summary)

        print(f"  Output saved: {output_path}")
        results.append({"file": filename, "status": "OK", "output": output_path})

    # 12. Summary
    print("\n=== Summary of processed files ===")
    ok_count = sum(1 for r in results if r["status"] == "OK")
    fail_count = sum(1 for r in results if r["status"] == "FAILED")
    print(f"  Total: {len(results)}  |  Success: {ok_count}  |  Failed: {fail_count}")
    for r in results:
        status_icon = "OK" if r["status"] == "OK" else "FAIL"
        print(f"  [{status_icon}] {r['file']}")
        if r["status"] == "FAILED":
            print(f"         Error: {r.get('error', 'unknown')}")

    # Write log file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = f"transtr_log_{timestamp}.txt"
    log_path = os.path.join(log_dir, log_filename)
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(f"Transtr Processing Log - {datetime.now().isoformat()}\n")
        f.write(f"Model: {model}\n")
        f.write(f"OS: {os_type}\n")
        f.write(f"Input dir: {input_dir}\n")
        f.write(f"Output dir: {output_dir}\n")
        f.write(f"Instructions: {instructions_path}\n")
        f.write(f"Total: {len(results)}  Success: {ok_count}  Failed: {fail_count}\n\n")
        for r in results:
            f.write(f"[{r['status']}] {r['file']}\n")
            if r["status"] == "FAILED":
                f.write(f"  Error: {r.get('error', 'unknown')}\n")

    print(f"\n  Log written: {log_path}")

    # 13. Exit
    print("\nDone. Exiting.")


if __name__ == "__main__":
    main()
