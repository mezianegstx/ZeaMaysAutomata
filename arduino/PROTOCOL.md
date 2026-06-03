# Protocole de communication Python → Arduino

## Paramètres fixes

| Paramètre | Valeur |
|-----------|--------|
| Grille    | 14 × 14 (196 cellules) |
| Baudrate  | 115200 |

## Format du paquet

La grille est envoyée en **bit-packing** : 1 bit par cellule, 8 cellules par octet.

```
[ cellules : 25 bytes ]
```

- Bit à `1` = cellule vivante
- Bit à `0` = cellule morte
- Ordre : ligne par ligne, de gauche à droite
- Le bit de poids fort (MSB) de chaque octet correspond à la cellule la plus à gauche
- Les 4 bits restants du dernier octet (196 = 24×8 + 4) sont mis à `0`

**Taille totale : `ceil(196 / 8) = 25 bytes`**

## Réponse de l'Arduino

Après réception et décompression, l'Arduino envoie un ACK :

```
0x06  (1 byte)
```

Le Python ferme la connexion série dès réception de cet octet.

## Exemple Python (sender.py)

```python
def _pack_cellules(cellules):
    taille = len(cellules)        # 196
    n_bytes = (taille + 7) // 8  # 25
    packed = bytearray(n_bytes)
    for i, bit in enumerate(cellules):
        if bit:
            packed[i // 8] |= (1 << (7 - (i % 8)))
    return bytes(packed)
```

## Exemple Arduino (réception)

```cpp
#define TAILLE  196   // 14 * 14
#define N_BYTES  25   // ceil(196 / 8)

uint8_t packed[N_BYTES];
Serial.readBytes((char*)packed, N_BYTES);

for (int i = 0; i < TAILLE; i++) {
    grille[i] = (packed[i / 8] >> (7 - (i % 8))) & 1;
}

Serial.write(0x06);  // ACK
```
