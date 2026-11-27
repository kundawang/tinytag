# SPDX-FileCopyrightText: 2026 tinytag Contributors
# SPDX-License-Identifier: MIT

# Generator for the ID3 comment (COM/COMM) test samples. The generated
# files contain an ID3v2 tag with fixed comment frames but no audio data;
# they are dedicated to the structured comment reader tests.

from __future__ import annotations

import os
import struct

SAMPLE_DIR = os.path.join(
    os.path.dirname(__file__), '..', 'tinytag', 'tests', 'samples')

# Fixed comment variants: two languages, the same language with different
# descriptions, and a duplicated frame (same language and description).
COMMENT_SPECS = [
    (0x00, b'eng', '', 'English comment without description'),
    (0x01, b'jpn', '', '日本語のコメント'),
    (0x03, b'eng', 'Production Notes', 'Recorded in Studio A'),
    (0x01, b'eng', 'Production Notes', 'Duplicate production note'),
    (0x00, b'eng', 'Mixing Notes', 'Mixed on an analog console'),
    (0x02, b'jpn', '', '日本語の UTF-16BE コメント'),
    (0x00, b'eng', '', 'English comment without description'),
]


def synchsafe(value: int) -> bytes:
    return bytes((
        (value >> 21) & 0x7F, (value >> 14) & 0x7F,
        (value >> 7) & 0x7F, value & 0x7F))


def text(encoding: int, value: str) -> bytes:
    if encoding == 0x00:
        return value.encode('latin-1') + b'\x00'
    if encoding == 0x01:
        return b'\xFF\xFE' + value.encode('utf-16-le') + b'\x00\x00'
    if encoding == 0x02:
        return value.encode('utf-16-be') + b'\x00\x00'
    return value.encode('utf-8') + b'\x00'


def comment_frame(major: int,
                  encoding: int,
                  language: bytes,
                  description: str,
                  value: str) -> bytes:
    frame_id = b'COM' if major == 2 else b'COMM'
    content = (
        bytes((encoding,)) + language
        + text(encoding, description) + text(encoding, value))
    if major == 2:
        header = frame_id + struct.pack('>I', len(content))[1:]
    elif major == 4:
        header = frame_id + synchsafe(len(content)) + b'\x00\x00'
    else:
        header = frame_id + struct.pack('>I', len(content)) + b'\x00\x00'
    return header + content


def build_tag(major: int, frames: list[bytes]) -> bytes:
    body = b''.join(frames)
    header = b'ID3' + bytes((major, 0)) + b'\x00' + synchsafe(len(body))
    return header + body


def main() -> None:
    for major, filename in (
        (3, 'id3_comments_v23.mp3'),
        (4, 'id3_comments_v24.mp3'),
        (2, 'id3_comments_v22.mp3'),
    ):
        frames = []
        for encoding, language, description, value in COMMENT_SPECS:
            if major == 2:
                # ID3v2.2 only supports ISO-8859-1 (0) and UTF-16 BOM (1)
                if encoding == 0x02:
                    encoding = 0x01
                elif encoding == 0x03:
                    encoding = 0x00
            frames.append(comment_frame(
                major, encoding, language, description, value))
        path = os.path.join(SAMPLE_DIR, filename)
        with open(path, 'wb') as handle:
            handle.write(build_tag(major, frames))
        print(f'wrote {path}')


if __name__ == '__main__':
    main()
