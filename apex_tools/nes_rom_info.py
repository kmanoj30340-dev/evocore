import sys

def parse_nes_header(data):
    if len(data) < 16 or data[:4] != b'NES\x1a':
        return None
    prg = data[4]
    chr_ = data[5]
    flags6 = data[6]
    flags7 = data[7]
    mapper = (flags7 & 0xF0) | (flags6 >> 4)
    mirroring = 'Vertical' if flags6 & 0x01 else 'Horizontal'
    battery = bool(flags6 & 0x02)
    trainer = bool(flags6 & 0x04)
    return {
        'PRG_ROM_size_KB': prg * 16,
        'CHR_ROM_size_KB': chr_ * 8,
        'Mapper': mapper,
        'Mirroring': mirroring,
        'Battery_backed': battery,
        'Trainer_present': trainer
    }

def main():
    if len(sys.argv) < 2:
        print('Usage: python nes_rom_info.py <path_to_rom.nes>')
        return
    path = sys.argv[1]
    try:
        with open(path, 'rb') as f:
            header = f.read(16)
        info = parse_nes_header(header)
        if not info:
            print('Not a valid iNES file.')
            return
        for k, v in info.items():
            print(f'{k}: {v}')
    except Exception as e:
        print('Error:', e)

if __name__ == '__main__':
    main()