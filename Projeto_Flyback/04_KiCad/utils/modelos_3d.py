"""Modelos 3D simples (VRML, caixas e cilindros) para os footprints proprios sem modelo. Unidade do VRML no KiCad: 0,1 pol (2,54 mm);
origem = origem do footprint; eixo y do VRML para cima (y do footprint para baixo).
Uso: python utils/modelos_3d.py  (a partir de 04_KiCad) -> fonte.3dshapes/*.wrl
"""
from pathlib import Path

DEST = Path(__file__).resolve().parent.parent / "fonte.3dshapes"
U = 2.54
MAT = "appearance Appearance { material Material { diffuseColor %s specularColor 0.3 0.3 0.3 shininess 0.3 } }"


def caixa(cx, cy, z0, lx, ly, h, cor):
    return ("Transform { translation %.4f %.4f %.4f children [ Shape { %s geometry Box { size %.4f %.4f %.4f } } ] }"
            % (cx / U, -cy / U, (z0 + h / 2) / U, MAT % cor, lx / U, ly / U, h / U))


def cilindro(cx, cy, z0, d, h, cor, eixo="z"):
    """eixo z: em pe; eixo x ou y: deitado (disco em pe)"""
    rot = {"z": "1 0 0 1.5708", "x": "0 0 1 1.5708", "y": "0 0 1 0"}[eixo]
    return ("Transform { translation %.4f %.4f %.4f rotation %s children [ Shape { %s geometry Cylinder { radius %.4f height %.4f } } ] }"
            % (cx / U, -cy / U, (z0 + (h / 2 if eixo == "z" else d / 2)) / U, rot, MAT % cor, d / 2 / U, h / U))


def grava(nome, formas):
    (DEST / nome).write_text("#VRML V2.0 utf8\n" + "\n".join(formas) + "\n", encoding="utf-8")
    print(nome, len(formas), "formas")


PRETO, COBRE, FERRITE, AZUL, VERDE = "0.12 0.12 0.12", "0.80 0.45 0.20", "0.30 0.30 0.32", "0.15 0.35 0.75", "0.10 0.40 0.20"
# choke de modo comum 17 x 19 mm (UU10,5): base, nucleo e dois enrolamentos; centro dos pinos em (6,25; 5,0)
grava("Choke_CM_17x19.wrl", [
    caixa(6.25, 5.0, 0.0, 19.0, 17.0, 2.5, PRETO),
    caixa(6.25, 5.0, 2.5, 17.0, 4.5, 16.0, FERRITE),
    caixa(6.25, 0.5, 4.5, 10.0, 6.5, 11.0, COBRE),
    caixa(6.25, 9.5, 4.5, 10.0, 6.5, 11.0, COBRE),
])
# dissipador Fischer FK 224 SA 220 (perfil U de 25 x 8,3 mm, 25 mm de altura): fundo e duas abas; origem no pino 1
ALU = "0.20 0.20 0.22"
grava("Dissipador_FK224.wrl", [
    caixa(11.9, 7.05, 0.0, 25.0, 1.2, 25.0, ALU),
    caixa(0.0, 2.9, 0.0, 1.2, 7.1, 25.0, ALU),
    caixa(23.8, 2.9, 0.0, 1.2, 7.1, 25.0, ALU),
])
# L2 em toroide T80-26 em pe (disco de 22 x 8,5 mm com o fio; nucleo amarelo aparecendo no meio); centro a 6,5 mm das ilhas
AMARELO = "0.85 0.75 0.15"
grava("L_Toroide_T80_em_pe.wrl", [
    cilindro(2.5, 6.5, 0.0, 22.0, 8.5, COBRE, eixo="x"),
    cilindro(2.5, 6.5, 5.0, 12.0, 8.7, AMARELO, eixo="x"),
])
