import tkinter as tk
from tkinter import scrolledtext
from tkinter import font as tkfont
from riscv_simulator import create_registers, create_memory, read_register, write_register, execute_instruction, read_memory
COLOR_BG_DARK = '#1e1e2e'
COLOR_BG_PANEL = '#282840'
COLOR_BG_EDITOR = '#1a1a2e'
COLOR_BG_CONSOLE = '#16162a'
COLOR_BG_BUTTON = '#3a3a5c'
COLOR_BG_BUTTON_HV = '#4a4a7c'
COLOR_TEXT = '#cdd6f4'
COLOR_TEXT_DIM = '#7f849c'
COLOR_TEXT_ACCENT = '#89b4fa'
COLOR_TEXT_VALUE = '#a6e3a1'
COLOR_TEXT_WARN = '#f38ba8'
COLOR_TEXT_KEYWORD = '#cba6f7'
COLOR_TEXT_HIGHLIGHT = '#f9e2af'
COLOR_BORDER = '#45475a'
COLOR_ACCENT = '#89b4fa'
FONT_FAMILY_MONO = 'Consolas'
FONT_FAMILY_UI = 'Segoe UI'
FONT_SIZE_CODE = 12
FONT_SIZE_REGS = 11
FONT_SIZE_UI = 10
FONT_SIZE_TITLE = 13
FONT_SIZE_HEADING = 16
registers = create_registers()
memory = create_memory()
program_lines = []
current_line_index = 0
is_running = False

def update_register_display():
    register_display.config(state=tk.NORMAL)
    register_display.delete('1.0', tk.END)
    for i in range(32):
        value = read_register(registers, i)
        reg_name = f'x{i}'
        line_text = f'  {reg_name:<5}= {value:>10}\n'
        register_display.insert(tk.END, line_text)
        line_number = i + 1
        if value != 0:
            start_pos = f'{line_number}.9'
            end_pos = f'{line_number}.end'
            register_display.tag_add('nonzero', start_pos, end_pos)
    register_display.tag_config('nonzero', foreground=COLOR_TEXT_VALUE)
    register_display.config(state=tk.DISABLED)

def update_memory_display():
    memory_display.config(state=tk.NORMAL)
    memory_display.delete('1.0', tk.END)
    if len(memory) == 0:
        memory_display.insert(tk.END, '  (no data stored yet)\n', 'dim')
        memory_display.tag_config('dim', foreground=COLOR_TEXT_DIM)
    else:
        for address in sorted(memory.keys()):
            value = memory[address]
            line_text = f'  [{address:>5}] = {value:>10}\n'
            memory_display.insert(tk.END, line_text, 'memval')
        memory_display.tag_config('memval', foreground=COLOR_TEXT_VALUE)
    memory_display.config(state=tk.DISABLED)

def write_to_console(message, tag='normal'):
    output_console.config(state=tk.NORMAL)
    output_console.insert(tk.END, message + '\n', tag)
    output_console.see(tk.END)
    output_console.config(state=tk.DISABLED)

def clear_console():
    output_console.config(state=tk.NORMAL)
    output_console.delete('1.0', tk.END)
    output_console.config(state=tk.DISABLED)

def highlight_current_line():
    code_editor.tag_remove('current_line', '1.0', tk.END)
    if is_running and current_line_index < len(program_lines):
        line_num = current_line_index + 1
        start = f'{line_num}.0'
        end = f'{line_num}.end'
        code_editor.tag_add('current_line', start, end)
        code_editor.tag_config('current_line', background='#3d3d6b', foreground=COLOR_TEXT_HIGHLIGHT)

def on_step():
    global program_lines, current_line_index, is_running
    if not is_running:
        code_text = code_editor.get('1.0', tk.END)
        all_lines = code_text.strip().split('\n')
        program_lines = []
        for line in all_lines:
            stripped = line.strip()
            if stripped != '' and (not stripped.startswith('#')):
                program_lines.append(line)
        if len(program_lines) == 0:
            write_to_console('No instructions to execute!', 'error')
            return
        is_running = True
        current_line_index = 0
        clear_console()
        write_to_console("Program loaded. Click 'Step' to execute one instruction at a time.", 'success')
        write_to_console('')
        highlight_current_line()
        return
    if current_line_index < len(program_lines):
        line = program_lines[current_line_index]
        write_to_console(f'>> {line.strip()}', 'trace')
        import io
        import sys
        capture = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = capture
        success = execute_instruction(registers, memory, line)
        sys.stdout = old_stdout
        captured_text = capture.getvalue()
        if captured_text.strip() != '':
            write_to_console(captured_text.rstrip(), 'normal')
        if not success:
            write_to_console(f'  Error executing: {line.strip()}', 'error')
        current_line_index = current_line_index + 1
        update_register_display()
        update_memory_display()
        highlight_current_line()
        if current_line_index >= len(program_lines):
            write_to_console('')
            write_to_console('-- Program execution complete --', 'success')
            is_running = False
            code_editor.tag_remove('current_line', '1.0', tk.END)

def on_run_all():
    global program_lines, current_line_index, is_running
    if not is_running:
        code_text = code_editor.get('1.0', tk.END)
        all_lines = code_text.strip().split('\n')
        program_lines = []
        for line in all_lines:
            stripped = line.strip()
            if stripped != '' and (not stripped.startswith('#')):
                program_lines.append(line)
        if len(program_lines) == 0:
            write_to_console('No instructions to execute!', 'error')
            return
        is_running = True
        current_line_index = 0
        clear_console()
        write_to_console('Running all instructions...', 'success')
        write_to_console('')
    import io
    import sys
    while current_line_index < len(program_lines):
        line = program_lines[current_line_index]
        write_to_console(f'>> {line.strip()}', 'trace')
        capture = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = capture
        success = execute_instruction(registers, memory, line)
        sys.stdout = old_stdout
        captured_text = capture.getvalue()
        if captured_text.strip() != '':
            write_to_console(captured_text.rstrip(), 'normal')
        if not success:
            write_to_console(f'  Error executing: {line.strip()}', 'error')
        current_line_index = current_line_index + 1
    write_to_console('')
    write_to_console('-- Program execution complete --', 'success')
    is_running = False
    update_register_display()
    update_memory_display()
    code_editor.tag_remove('current_line', '1.0', tk.END)

def on_reset():
    global registers, memory, program_lines, current_line_index, is_running
    registers = create_registers()
    memory = create_memory()
    program_lines = []
    current_line_index = 0
    is_running = False
    update_register_display()
    update_memory_display()
    clear_console()
    write_to_console('Simulator reset. All registers and memory cleared.', 'success')
    code_editor.tag_remove('current_line', '1.0', tk.END)
root = tk.Tk()
root.title('RISC-V Instruction Simulator')
root.configure(bg=COLOR_BG_DARK)
root.geometry('1280x750')
root.minsize(1000, 600)
title_frame = tk.Frame(root, bg=COLOR_BG_DARK, pady=8)
title_frame.pack(fill=tk.X)
title_label = tk.Label(title_frame, text='  RISC-V  Instruction Simulator', font=(FONT_FAMILY_UI, FONT_SIZE_HEADING, 'bold'), fg=COLOR_TEXT_ACCENT, bg=COLOR_BG_DARK, anchor='w')
title_label.pack(side=tk.LEFT, padx=12)
subtitle_label = tk.Label(title_frame, text='R-Type  |  I-Type  |  S-Type', font=(FONT_FAMILY_UI, FONT_SIZE_UI), fg=COLOR_TEXT_DIM, bg=COLOR_BG_DARK, anchor='e')
subtitle_label.pack(side=tk.RIGHT, padx=12)
main_frame = tk.Frame(root, bg=COLOR_BG_DARK)
main_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 4))
main_frame.columnconfigure(0, weight=5)
main_frame.columnconfigure(1, weight=2)
main_frame.rowconfigure(0, weight=1)
editor_frame = tk.Frame(main_frame, bg=COLOR_BG_PANEL, bd=1, relief=tk.FLAT)
editor_frame.grid(row=0, column=0, sticky='nsew', padx=(0, 4))
editor_title = tk.Label(editor_frame, text='  Assembly Code Editor', font=(FONT_FAMILY_UI, FONT_SIZE_TITLE, 'bold'), fg=COLOR_TEXT_ACCENT, bg=COLOR_BG_PANEL, anchor='w', pady=6)
editor_title.pack(fill=tk.X)
code_editor = scrolledtext.ScrolledText(editor_frame, font=(FONT_FAMILY_MONO, FONT_SIZE_CODE), bg=COLOR_BG_EDITOR, fg=COLOR_TEXT, insertbackground=COLOR_TEXT, selectbackground=COLOR_ACCENT, selectforeground=COLOR_BG_DARK, relief=tk.FLAT, wrap=tk.NONE, padx=10, pady=8, borderwidth=0, undo=True)
code_editor.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 4))
button_frame = tk.Frame(editor_frame, bg=COLOR_BG_PANEL, pady=6)
button_frame.pack(fill=tk.X, padx=4)

def create_button(parent, text, command, accent=False):
    bg_color = COLOR_ACCENT if accent else COLOR_BG_BUTTON
    fg_color = COLOR_BG_DARK if accent else COLOR_TEXT
    button = tk.Button(parent, text=text, command=command, font=(FONT_FAMILY_UI, FONT_SIZE_UI, 'bold'), fg=fg_color, bg=bg_color, activeforeground=fg_color, activebackground=COLOR_BG_BUTTON_HV, relief=tk.FLAT, padx=18, pady=6, cursor='hand2')
    return button
step_button = create_button(button_frame, 'Step', on_step, accent=True)
step_button.pack(side=tk.LEFT, padx=(4, 6))
run_button = create_button(button_frame, 'Run All', on_run_all)
run_button.pack(side=tk.LEFT, padx=(0, 6))
reset_button = create_button(button_frame, 'Reset', on_reset)
reset_button.pack(side=tk.LEFT, padx=(0, 4))
reg_mem_frame = tk.Frame(main_frame, bg=COLOR_BG_PANEL, bd=1, relief=tk.FLAT)
reg_mem_frame.grid(row=0, column=1, sticky='nsew', padx=(0, 4))
reg_title = tk.Label(reg_mem_frame, text='  Register File  (x0-x31)', font=(FONT_FAMILY_UI, FONT_SIZE_TITLE, 'bold'), fg=COLOR_TEXT_ACCENT, bg=COLOR_BG_PANEL, anchor='w', pady=6)
reg_title.pack(fill=tk.X)
register_display = scrolledtext.ScrolledText(reg_mem_frame, font=(FONT_FAMILY_MONO, FONT_SIZE_REGS), bg=COLOR_BG_EDITOR, fg=COLOR_TEXT, relief=tk.FLAT, wrap=tk.NONE, padx=6, pady=6, borderwidth=0, state=tk.DISABLED, cursor='arrow')
register_display.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 2))
mem_title = tk.Label(reg_mem_frame, text='  Data Memory', font=(FONT_FAMILY_UI, FONT_SIZE_TITLE, 'bold'), fg=COLOR_TEXT_ACCENT, bg=COLOR_BG_PANEL, anchor='w', pady=4)
mem_title.pack(fill=tk.X)
memory_display = scrolledtext.ScrolledText(reg_mem_frame, font=(FONT_FAMILY_MONO, FONT_SIZE_REGS), bg=COLOR_BG_EDITOR, fg=COLOR_TEXT, relief=tk.FLAT, wrap=tk.NONE, padx=6, pady=6, borderwidth=0, height=6, state=tk.DISABLED, cursor='arrow')
memory_display.pack(fill=tk.X, padx=4, pady=(0, 4))
console_frame = tk.Frame(root, bg=COLOR_BG_PANEL, bd=1, relief=tk.FLAT)
console_frame.pack(fill=tk.X, padx=8, pady=(0, 8))
console_title = tk.Label(console_frame, text='  Output Console', font=(FONT_FAMILY_UI, FONT_SIZE_TITLE, 'bold'), fg=COLOR_TEXT_ACCENT, bg=COLOR_BG_PANEL, anchor='w', pady=4)
console_title.pack(fill=tk.X)
output_console = scrolledtext.ScrolledText(console_frame, font=(FONT_FAMILY_MONO, FONT_SIZE_UI), bg=COLOR_BG_CONSOLE, fg=COLOR_TEXT, relief=tk.FLAT, wrap=tk.WORD, padx=10, pady=6, height=8, borderwidth=0, state=tk.DISABLED, cursor='arrow')
output_console.pack(fill=tk.X, padx=4, pady=(0, 4))
output_console.tag_config('normal', foreground=COLOR_TEXT)
output_console.tag_config('success', foreground=COLOR_TEXT_VALUE)
output_console.tag_config('error', foreground=COLOR_TEXT_WARN)
output_console.tag_config('trace', foreground=COLOR_TEXT_ACCENT)
update_register_display()
update_memory_display()
write_to_console('Welcome to the RISC-V Instruction Simulator!', 'success')
write_to_console("Type your assembly code in the editor, then click 'Step' or 'Run All'.", 'normal')
write_to_console('')
root.mainloop()