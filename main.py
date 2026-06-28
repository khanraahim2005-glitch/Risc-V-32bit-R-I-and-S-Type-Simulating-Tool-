def create_registers():
    registers = []
    for i in range(32):
        registers.append(0)
    return registers

def create_memory():
    memory = {}
    return memory

def read_register(registers, reg_number):
    value = registers[reg_number]
    return value

def write_register(registers, reg_number, value):
    if reg_number == 0:
        return
    registers[reg_number] = value

def parse_register_name(register_text):
    cleaned = register_text.strip().strip(',')
    number_part = cleaned[1:]
    reg_number = int(number_part)
    return reg_number

def parse_instruction(line):
    line = line.strip()
    if line == '' or line.startswith('#'):
        return None
    line = line.lower()
    line = line.replace(',', ' ')
    tokens = line.split()
    operation = tokens[0]
    r_type_operations = ['add', 'sub', 'and', 'or']
    if operation in r_type_operations:
        rd = parse_register_name(tokens[1])
        rs1 = parse_register_name(tokens[2])
        rs2 = parse_register_name(tokens[3])
        parsed = {'type': 'R', 'operation': operation, 'rd': rd, 'rs1': rs1, 'rs2': rs2}
        return parsed
    i_type_arithmetic = ['addi', 'andi', 'ori']
    if operation in i_type_arithmetic:
        rd = parse_register_name(tokens[1])
        rs1 = parse_register_name(tokens[2])
        imm = int(tokens[3])
        parsed = {'type': 'I', 'operation': operation, 'rd': rd, 'rs1': rs1, 'imm': imm}
        return parsed
    if operation == 'lw':
        rd = parse_register_name(tokens[1])
        offset_and_base = tokens[2]
        parts = offset_and_base.split('(')
        offset_str = parts[0]
        base_str = parts[1]
        base_str = base_str.replace(')', '')
        offset = int(offset_str)
        rs1 = parse_register_name(base_str)
        parsed = {'type': 'I', 'operation': 'lw', 'rd': rd, 'rs1': rs1, 'imm': offset}
        return parsed
    if operation == 'sw':
        rs2 = parse_register_name(tokens[1])
        offset_and_base = tokens[2]
        parts = offset_and_base.split('(')
        offset_str = parts[0]
        base_str = parts[1].replace(')', '')
        offset = int(offset_str)
        rs1 = parse_register_name(base_str)
        parsed = {'type': 'S', 'operation': 'sw', 'rs1': rs1, 'rs2': rs2, 'imm': offset}
        return parsed
    print(f"ERROR: Unknown or unsupported instruction: '{operation}'")
    return None

def execute_r_type(registers, parsed_instruction):
    operation = parsed_instruction['operation']
    rd = parsed_instruction['rd']
    rs1 = parsed_instruction['rs1']
    rs2 = parsed_instruction['rs2']
    value_rs1 = read_register(registers, rs1)
    value_rs2 = read_register(registers, rs2)
    result = 0
    if operation == 'add':
        result = value_rs1 + value_rs2
    elif operation == 'sub':
        result = value_rs1 - value_rs2
    elif operation == 'and':
        result = value_rs1 & value_rs2
    elif operation == 'or':
        result = value_rs1 | value_rs2
    write_register(registers, rd, result)
    print(f'  EXECUTED: {operation} x{rd}, x{rs1}, x{rs2}')
    print(f'    => x{rs1} = {value_rs1}, x{rs2} = {value_rs2}')
    print(f'    => Result = {result}, stored in x{rd}')
    print(f'    => x{rd} is now = {read_register(registers, rd)}')
    print()

def read_memory(memory, address):
    value = memory.get(address, 0)
    return value

def write_memory(memory, address, value):
    memory[address] = value

def execute_i_type(registers, memory, parsed_instruction):
    operation = parsed_instruction['operation']
    rd = parsed_instruction['rd']
    rs1 = parsed_instruction['rs1']
    imm = parsed_instruction['imm']
    value_rs1 = read_register(registers, rs1)
    result = 0
    if operation == 'addi':
        result = value_rs1 + imm
    elif operation == 'andi':
        result = value_rs1 & imm
    elif operation == 'ori':
        result = value_rs1 | imm
    elif operation == 'lw':
        address = value_rs1 + imm
        result = read_memory(memory, address)
        print(f'  EXECUTED: lw x{rd}, {imm}(x{rs1})')
        print(f'    => Base x{rs1} = {value_rs1}, Offset = {imm}')
        print(f'    => Address = {value_rs1} + {imm} = {address}')
        print(f'    => Loaded value {result} from memory[{address}]')
        write_register(registers, rd, result)
        print(f'    => x{rd} is now = {read_register(registers, rd)}')
        print()
        return
    write_register(registers, rd, result)
    print(f'  EXECUTED: {operation} x{rd}, x{rs1}, {imm}')
    print(f'    => x{rs1} = {value_rs1}, immediate = {imm}')
    print(f'    => Result = {result}, stored in x{rd}')
    print(f'    => x{rd} is now = {read_register(registers, rd)}')
    print()

def execute_s_type(registers, memory, parsed_instruction):
    operation = parsed_instruction['operation']
    rs1 = parsed_instruction['rs1']
    rs2 = parsed_instruction['rs2']
    offset = parsed_instruction['imm']
    base_address = read_register(registers, rs1)
    store_value = read_register(registers, rs2)
    address = base_address + offset
    write_memory(memory, address, store_value)
    print(f'  EXECUTED: sw x{rs2}, {offset}(x{rs1})')
    print(f'    => Base x{rs1} = {base_address}, Offset = {offset}')
    print(f'    => Address = {base_address} + {offset} = {address}')
    print(f'    => Stored value {store_value} (from x{rs2}) into memory[{address}]')
    print(f'    => memory[{address}] is now = {read_memory(memory, address)}')
    print()

def execute_instruction(registers, memory, line):
    parsed = parse_instruction(line)
    if parsed is None:
        return False
    instruction_type = parsed['type']
    if instruction_type == 'R':
        execute_r_type(registers, parsed)
        return True
    elif instruction_type == 'I':
        execute_i_type(registers, memory, parsed)
        return True
    elif instruction_type == 'S':
        execute_s_type(registers, memory, parsed)
        return True
    print(f"ERROR: Instruction type '{instruction_type}' not recognized.")
    return False

def print_registers(registers):
    print('=' * 50)
    print('       REGISTER FILE STATE')
    print('=' * 50)
    for i in range(32):
        value = read_register(registers, i)
        register_name = f'x{i}'
        print(f'  {register_name:<4} = {value:>10}', end='')
        if (i + 1) % 4 == 0:
            print()
    print('=' * 50)
    print()
if __name__ == '__main__':
    print()
    print('=' * 60)
    print('  RISC-V SIMULATOR -- Phase 2: Full Instruction Test')
    print('=' * 60)
    print()
    registers = create_registers()
    memory = create_memory()
    print('SETUP: Setting x2 = 10 and x3 = 25 manually.')
    print()
    write_register(registers, 2, 10)
    write_register(registers, 3, 25)
    print('--- INITIAL REGISTER STATE ---')
    print_registers(registers)
    test_program = ['add x1, x2, x3', 'sub x4, x3, x2', 'and x5, x2, x3', 'or  x6, x2, x3', 'add x0, x2, x3', 'addi x7, x0, 100', 'addi x8, x7, 50', 'andi x9, x3, 15', 'ori  x10, x2, 5', 'sw x8, 0(x7)', 'lw x11, 0(x7)', 'sw x1, 4(x7)', 'lw x12, 4(x7)']
    print('--- EXECUTING INSTRUCTIONS ---')
    print()
    for line in test_program:
        print(f'>> {line}')
        execute_instruction(registers, memory, line)
    print('--- FINAL REGISTER STATE ---')
    print_registers(registers)
    print('--- MEMORY STATE ---')
    if len(memory) == 0:
        print('  (empty)')
    else:
        for address in sorted(memory.keys()):
            value = memory[address]
            print(f'  memory[{address}] = {value}')
    print()
    print('--- VERIFICATION ---')
    print()
    print('  R-Type:')
    print(f'    x0  = {registers[0]:>5}  (expected:   0  -- hardwired zero)')
    print(f'    x1  = {registers[1]:>5}  (expected:  35  -- 10 + 25)')
    print(f'    x4  = {registers[4]:>5}  (expected:  15  -- 25 - 10)')
    print(f'    x5  = {registers[5]:>5}  (expected:   8  -- 10 AND 25)')
    print(f'    x6  = {registers[6]:>5}  (expected:  27  -- 10 OR 25)')
    print()
    print('  I-Type (arithmetic):')
    print(f'    x7  = {registers[7]:>5}  (expected: 100  -- addi x7, x0, 100)')
    print(f'    x8  = {registers[8]:>5}  (expected: 150  -- addi x8, x7, 50)')
    print(f'    x9  = {registers[9]:>5}  (expected:   9  -- andi x9, x3, 15)')
    print(f'    x10 = {registers[10]:>5}  (expected:  15  -- ori x10, x2, 5)')
    print()
    print('  S-Type (store) + I-Type (load) round-trip:')
    print(f"    memory[100] = {memory.get(100, '?'):>5}  (expected: 150  -- sw x8, 0(x7))")
    print(f'    x11 = {registers[11]:>5}  (expected: 150  -- lw x11, 0(x7))')
    print(f"    memory[104] = {memory.get(104, '?'):>5}  (expected:  35  -- sw x1, 4(x7))")
    print(f'    x12 = {registers[12]:>5}  (expected:  35  -- lw x12, 4(x7))')
    print()
    all_correct = registers[0] == 0 and registers[1] == 35 and (registers[4] == 15) and (registers[5] == 8) and (registers[6] == 27) and (registers[7] == 100) and (registers[8] == 150) and (registers[9] == 9) and (registers[10] == 15) and (memory.get(100) == 150) and (registers[11] == 150) and (memory.get(104) == 35) and (registers[12] == 35)
    if all_correct:
        print('[PASS] ALL TESTS PASSED! Phase 2 backend is working correctly.')
    else:
        print('[FAIL] SOME TESTS FAILED. Check the output above.')
    print()