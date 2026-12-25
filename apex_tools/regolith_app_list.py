import os

def main():
    config_path = os.path.expanduser('~/.config/regolith/i3/config')
    if not os.path.isfile(config_path):
        print(f'Config file not found at {config_path}')
        return
    bindings = []
    with open(config_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line.startswith('bindsym'):
                parts = line.split()
                if len(parts) >= 3:
                    # bindsym <key> <command>
                    key = ' '.join(parts[1:-1])
                    cmd = parts[-1]
                    bindings.append((key, cmd))
    if not bindings:
        print('No keybindings found in Regolith config.')
    else:
        print('Regolith keybindings:')
        for k, c in bindings:
            print(f'{k} -> {c}')

if __name__ == '__main__':
    main()