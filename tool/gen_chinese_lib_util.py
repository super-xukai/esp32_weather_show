#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re
import sys
import argparse
from typing import Dict, List, Tuple

def parse_text1(path: str) -> List[Tuple[str, str]]:
    """
    解析文本1，每行预期格式类似：
    连\t15253406\tE8BF9E\t36830\t8FDE
    返回一个列表，保持原始顺序，每项 (char, hexcode)。
    """
    items = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = re.split(r'\s+', line)
            if len(parts) < 3:
                continue
            ch = parts[0]
            hexcode = parts[2]
            # 规范化为大写并确保以0x开头
            hexcode = hexcode.strip()
            if hexcode.startswith('0x') or hexcode.startswith('0X'):
                hexcode = hexcode[2:]
            hexcode = hexcode.upper()
            items.append((ch, '0x' + hexcode))
    return items

def parse_text2(path: str) -> Tuple[Dict[str, List[str]], Dict[int, List[str]]]:
    """
    解析文本2，提取所有 32 字节的数组以及注释中的中文字符和索引。
    返回两个映射：
      char_to_bytes: 中文字符 -> ["0x00", "0x20", ...] (32 项)
      idx_to_bytes: 索引(int) -> [...] 
    支持的注释形式示例： /*"连",0*/ 或 /* 连,0 */ 等。
    """
    content = open(path, 'r', encoding='utf-8').read()
    # 匹配 32 个 0xNN 项，后面跟注释包含中文和索引
    pattern = re.compile(
        r'((?:0x[0-9A-Fa-f]{2}\s*,\s*){31}0x[0-9A-Fa-f]{2})\s*,?\s*/\*\s*"?([^",\*]+?)"?\s*,\s*(\d+)\s*\*/',
        re.DOTALL
    )
    char_map: Dict[str, List[str]] = {}
    idx_map: Dict[int, List[str]] = {}
    for m in pattern.finditer(content):
        bytes_str = m.group(1)
        ch = m.group(2).strip()
        idx = int(m.group(3))
        # 提取所有 0xNN 项，保持原始大小写但规范为 0xXX 大写
        bytes_list = [("0x" + b.strip()[2:].upper()) for b in re.findall(r'0x[0-9A-Fa-f]{2}', bytes_str)]
        if len(bytes_list) != 32:
            # 忽略不完整的
            continue
        char_map[ch] = bytes_list
        idx_map[idx] = bytes_list
    # 备选方案：若文件开头有“连(0) 接(1) 中(2)”之类的映射行，可解析索引->字符（辅助找不到注释时）
    header_map = {}
    hdr_match = re.search(r'^[\s\S]*?^\s*([^\n\r]+)\s*$', content, re.MULTILINE)
    # 上面只是保留，不强制使用
    return char_map, idx_map

def format_output(items: List[Tuple[str, str]], char_map: Dict[str, List[str]]) -> str:
    """
    根据 items 列表（char, hexcode）和 char_map 输出目标文本格式。
    """
    out_lines = []
    for ch, hexcode in items:
        bytes_list = char_map.get(ch)
        if bytes_list is None:
            # 如果找不到，尝试根据字符的 Unicode 编码作为 utf-8 bytes hex 形式去找（不保证存在）
            sys.stderr.write(f"Warning: 未在文本2中找到字符 '{ch}' 的字模，跳过或留空占位。\n")
            # 生成 32 个 0x00 占位以保持结构（可按需改为跳过）
            bytes_list = ['0x00'] * 32
        # 把 32 字节分成两行 16 个一行
        first16 = ','.join(bytes_list[:16])
        second16 = ','.join(bytes_list[16:])
        out_lines.append(f"\t{hexcode}:")
        out_lines.append("    [" + first16 + ",")
        out_lines.append("     " + second16 + "],  # " + ch)
        out_lines.append("")  # 空行分隔
    return '\n'.join(out_lines)

def main():
    parser = argparse.ArgumentParser(description='根据文本1与文本2生成指定格式文本3')
    parser.add_argument('text1', help='文本1 文件路径（含中文与 hexcode）')
    parser.add_argument('text2', help='文本2 文件路径（含字模数组）')
    parser.add_argument('--out', '-o', help='输出文件路径（默认打印到 stdout）', default=None)
    args = parser.parse_args()

    items = parse_text1(args.text1)
    char_map, idx_map = parse_text2(args.text2)

    # 输出按照文本1顺序
    result = format_output(items, char_map)

    if args.out:
        with open(args.out, 'w', encoding='utf-8') as f:
            f.write(result)
    else:
        print(result)

if __name__ == '__main__':
    main()