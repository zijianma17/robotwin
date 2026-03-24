#!/usr/bin/env python
import re
import argparse
from pathlib import Path

# 匹配 ANSI 颜色码
ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")

# 匹配 Success rate 行
RATE_RE = re.compile(
    r"Success rate:\s*(\d+)\s*/\s*(\d+)\s*=>\s*([0-9.]+)%"
)

def extract_final_rate(log_path: Path):
    """从单个 log 文件中提取最后一条成功率记录。"""
    last_match = None
    with log_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            clean = ANSI_RE.sub("", line)
            if "Success rate:" not in clean:
                continue
            m = RATE_RE.search(clean)
            if m:
                last_match = m
    if last_match is None:
        return None
    suc = int(last_match.group(1))
    total = int(last_match.group(2))
    rate = float(last_match.group(3))
    return suc, total, rate

def summarize_logs(log_dir: Path):
    """遍历 log_dir 下所有任务 log，生成汇总_详细.txt。"""
    if not log_dir.is_dir():
        raise FileNotFoundError(f"日志目录不存在: {log_dir}")

    out_file = log_dir / "汇总_详细.txt"
    records = []

    for log_path in sorted(log_dir.glob("*.log")):
        # 跳过 slurm / out / err
        if log_path.name in {"out.log", "err.log"} or log_path.name.startswith("slurm_"):
            continue

        task_name = log_path.stem
        result = extract_final_rate(log_path)
        if result is None:
            records.append(
                (task_name, None, None, None)
            )
            continue

        suc, total, rate = result
        records.append((task_name, suc, total, rate))

    # 计算对齐宽度
    if records:
        name_width = max(len(r[0]) for r in records)
    else:
        name_width = 10

    with out_file.open("w", encoding="utf-8") as f:
        f.write("本次 evaluation 各任务最终成功率汇总\n")
        f.write(f"日志目录: {log_dir}\n\n")
        header = (
            f"{'任务名称'.ljust(name_width)}  "
            f"{'成功次数'.rjust(9)}  "
            f"{'总次数'.rjust(6)}  "
            f"{'成功率'.rjust(8)}"
        )
        f.write(header + "\n")
        f.write("-" * len(header) + "\n")

        for name, suc, total, rate in records:
            if suc is None:
                f.write(f"{name.ljust(name_width)}  无有效成功率记录（可能任务未正常结束或没有 Success rate 行）\n")
            else:
                f.write(
                    f"{name.ljust(name_width)}  "
                    f"{str(suc).rjust(9)}  "
                    f"{str(total).rjust(6)}  "
                    f"{(f'{rate:.1f}%').rjust(8)}\n"
                )

    print(f"已写出汇总文件: {out_file}")

def main():
    parser = argparse.ArgumentParser(
        description="汇总 RoboTwin Motus evaluation 各任务成功率"
    )
    parser.add_argument(
        "-f", "--folder",
        required=True,
        help="logs_XXXXXX_XXXXXX 目录的绝对路径，例如 "
             '"/storage/.../policy/Motus/logs_20260311_214612"'
    )
    args = parser.parse_args()

    log_dir = Path(args.folder).expanduser().resolve()
    summarize_logs(log_dir)

if __name__ == "__main__":
    main()