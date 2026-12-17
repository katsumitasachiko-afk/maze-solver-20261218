#!/usr/bin/env python3
import os
import sys

def solve_maze_padded(data: bytes) -> int:
    """Bidirectional BFS on padded bytearray grid. Returns distance or -1."""
    # Find stride (width + 1 for newline)
    stride = data.find(b'\n') + 1
    if stride == 0:  # single row, no newline
        stride = len(data) + 1
    
    # Zero-wall shortcut: if no '#' (35), answer is Manhattan distance
    # Count walls in maze data (excluding padding newlines)
    if data.count(35) == 0:
        # Find S and E positions
        s_idx = data.find(83)
        e_idx = data.find(69)
        if s_idx >= 0 and e_idx >= 0:
            width = stride - 1
            sr, sc = divmod(s_idx, stride)
            er, ec = divmod(e_idx, stride)
            return abs(sr - er) + abs(sc - ec)
    
    # Build padded grid: top/bottom walls, left/right walls via stride
    # Grid layout: [top wall row][maze rows with wall columns][bottom wall row]
    grid = bytearray(b'#' * stride + data + b'#' * stride)
    
    # Find start and end positions in padded grid
    s = grid.find(83)  # 'S'
    e = grid.find(69)  # 'E'
    
    # Mark start=1 (forward visited), end=2 (backward visited), open=46 ('.')
    grid[s] = 1
    grid[e] = 2
    
    fa = [s]  # forward frontier
    fb = [e]  # backward frontier
    da = 0
    db = 0
    stride_val = stride  # local alias for faster access
    
    while fa and fb:
        # Expand smaller frontier
        if len(fa) <= len(fb):
            da += 1
            nf = []
            ap = nf.append
            for p in fa:
                # Left
                n = p - 1
                c = grid[n]
                if c == 46:
                    grid[n] = 1
                    ap(n)
                elif c == 2:
                    return da + db
                # Right
                n = p + 1
                c = grid[n]
                if c == 46:
                    grid[n] = 1
                    ap(n)
                elif c == 2:
                    return da + db
                # Up
                n = p - stride_val
                c = grid[n]
                if c == 46:
                    grid[n] = 1
                    ap(n)
                elif c == 2:
                    return da + db
                # Down
                n = p + stride_val
                c = grid[n]
                if c == 46:
                    grid[n] = 1
                    ap(n)
                elif c == 2:
                    return da + db
            fa = nf
        else:
            db += 1
            nf = []
            ap = nf.append
            for p in fb:
                # Left
                n = p - 1
                c = grid[n]
                if c == 46:
                    grid[n] = 2
                    ap(n)
                elif c == 1:
                    return da + db
                # Right
                n = p + 1
                c = grid[n]
                if c == 46:
                    grid[n] = 2
                    ap(n)
                elif c == 1:
                    return da + db
                # Up
                n = p - stride_val
                c = grid[n]
                if c == 46:
                    grid[n] = 2
                    ap(n)
                elif c == 1:
                    return da + db
                # Down
                n = p + stride_val
                c = grid[n]
                if c == 46:
                    grid[n] = 2
                    ap(n)
                elif c == 1:
                    return da + db
            fb = nf
    return -1


def parse_mazes(data: bytes):
    """Parse input into list of maze byte strings (each ending with newline)."""
    mazes = []
    lines = data.split(b'\n')
    i = 0
    while i < len(lines):
        # Skip empty lines
        while i < len(lines) and len(lines[i]) == 0:
            i += 1
        if i >= len(lines):
            break
        # Collect maze lines
        maze_lines = []
        while i < len(lines) and len(lines[i]) > 0:
            maze_lines.append(lines[i])
            i += 1
        if maze_lines:
            # Reconstruct with newlines
            maze_data = b'\n'.join(maze_lines) + b'\n'
            mazes.append(maze_data)
    return mazes


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    
    # Try to find input file
    try:
        input_files = [f for f in os.listdir(input_dir) if f.endswith('.in')]
    except FileNotFoundError:
        input_files = []
    
    if input_files:
        # File-based I/O
        input_file = os.path.join(input_dir, input_files[0])
        output_file = os.path.join(output_dir, input_files[0].replace('.in', '.out'))
        
        with open(input_file, 'rb') as f:
            data = f.read()
        
        # Ensure output directory exists
        os.makedirs(output_dir, mode=0o755, exist_ok=True)
        
        mazes = parse_mazes(data)
        results = []
        for maze_data in mazes:
            dist = solve_maze_padded(maze_data)
            results.append(str(dist))
        
        with open(output_file, 'w') as f:
            f.write('\n'.join(results))
            f.write('\n')
        
        # Ensure output file is readable (0644)
        os.chmod(output_file, 0o644)
    else:
        # Fallback: stdin -> stdout
        data = sys.stdin.buffer.read()
        if not data:
            return
        mazes = parse_mazes(data)
        results = []
        for maze_data in mazes:
            dist = solve_maze_padded(maze_data)
            results.append(str(dist))
        sys.stdout.write('\n'.join(results))
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()