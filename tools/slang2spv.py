#!/usr/bin/env python3
"""Converte shaders .slang (RetroArch) em SPIR-V: <nome>.vert.spv e <nome>.frag.spv.

Uso:  python3 slang2spv.py <arquivo.slang | pasta | arquivo.zip> [-o saida]

- Separa o .slang nos estágios (#pragma stage vertex/fragment), tira os #pragma parameter/name/format e
  resolve #include "..." relativos.
- Grava também o GLSL de cada estágio (<nome>.vert.glsl / .frag.glsl).
- Também aceita GLSL de um estágio só (arquivo .frag ou .vert, ex.: present.frag): sai <nome>.frag.spv / <nome>.vert.spv.
- Compila com glslangValidator (-V -g) se estiver no PATH (apt: glslang-tools; Vulkan SDK). Sem ele, só gera os GLSL.
"""
import os, re, shutil, subprocess, sys, tempfile, zipfile

STAGE = re.compile(r'^\s*#pragma\s+stage\s+(vertex|fragment)\s*$')
DROP = re.compile(r'^\s*#pragma\s+(parameter|name|format)\b')
INCL = re.compile(r'^\s*#include\s+"([^"]+)"\s*$')


def read_inlined(path, seen=()):
    path = os.path.abspath(path)
    if path in seen:
        raise SystemExit('#include circular: ' + path)
    out = []
    for line in open(path, encoding='utf-8', errors='replace').read().splitlines():
        m = INCL.match(line)
        if m:
            out.append(read_inlined(os.path.join(os.path.dirname(path), m.group(1)), seen + (path,)))
        else:
            out.append(line)
    return '\n'.join(out)


def split_stages(text):
    common, cur, parts = [], None, {'vertex': [], 'fragment': []}
    for line in text.splitlines():
        m = STAGE.match(line)
        if m:
            cur = m.group(1)
            continue
        if DROP.match(line):
            continue
        (common if cur is None else parts[cur]).append(line)
    return '\n'.join(common), {k: '\n'.join(v) for k, v in parts.items()}


def convert(slang, outdir, compiler):
    base = os.path.splitext(os.path.basename(slang))[0]
    common, parts = split_stages(read_inlined(slang))
    if not parts['vertex'].strip() or not parts['fragment'].strip():
        print('  [pula] %s: sem #pragma stage vertex/fragment' % slang)
        return 0
    ok = 0
    for stage, ext, flag in (('vertex', 'vert', 'vert'), ('fragment', 'frag', 'frag')):
        glsl = os.path.join(outdir, '%s.%s.glsl' % (base, ext))
        # #version tem de ser a primeira linha: ele vem no trecho comum
        open(glsl, 'w', encoding='utf-8').write(common + '\n' + parts[stage] + '\n')
        spv = os.path.join(outdir, '%s.%s.spv' % (base, ext))
        if not compiler:
            continue
        r = subprocess.run([compiler, '-V', '-g', '-S', flag, glsl, '-o', spv], capture_output=True, text=True)
        if r.returncode != 0:
            print('  [ERRO] %s (%s):\n%s%s' % (base, stage, r.stdout, r.stderr))
        else:
            ok += 1
            print('  ok  %s' % os.path.basename(spv))
    return ok


def convert_plain(path, outdir, compiler):
    """GLSL de um estágio só: present.frag -> present.frag.spv"""
    name = os.path.basename(path)  # present.frag
    flag = 'frag' if name.endswith('.frag') else 'vert'
    spv = os.path.join(outdir, name + '.spv')
    if not compiler:
        print('  [pula] %s: sem glslangValidator' % name)
        return 0
    r = subprocess.run([compiler, '-V', '-g', '-S', flag, path, '-o', spv], capture_output=True, text=True)
    if r.returncode != 0:
        print('  [ERRO] %s:\n%s%s' % (name, r.stdout, r.stderr))
        return 0
    print('  ok  %s' % os.path.basename(spv))
    return 1


def main():
    args = sys.argv[1:]
    out = 'spv_out'
    if '-o' in args:
        i = args.index('-o')
        out = args[i + 1]
        del args[i:i + 2]
    if not args:
        raise SystemExit(__doc__)
    src = args[0]
    tmp = None
    if src.lower().endswith('.zip'):
        tmp = tempfile.mkdtemp()
        zipfile.ZipFile(src).extractall(tmp)
        src = tmp
    files = []
    if os.path.isdir(src):
        for r, _, fs in os.walk(src):
            files += [os.path.join(r, f) for f in sorted(fs) if f.endswith(('.slang', '.frag', '.vert'))]
    else:
        files = [src]
    compiler = shutil.which('glslangValidator') or shutil.which('glslang')
    if not compiler:
        print('AVISO: glslangValidator não encontrado; só vou gerar os .glsl (instale glslang-tools ou o Vulkan SDK).')
    os.makedirs(out, exist_ok=True)
    total = sum((convert_plain if f.endswith(('.frag', '.vert')) else convert)(f, out, compiler) for f in files)
    print('%d arquivo(s) .slang, %d .spv gerado(s) em %s' % (len(files), total, out))
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)
    if compiler and total == 0:
        sys.exit(1)


if __name__ == '__main__':
    main()
 
