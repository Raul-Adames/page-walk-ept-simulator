import sys
import csv
from typing import Tuple


def read_file(file):
    vopen = open(file, "r")
    lines = csv.DictReader(vopen)
    return lines


def get_offsets(virtual_address: int) -> Tuple[int, int, int, int, int]:
    return (
        (virtual_address & 0x0000FF8000000000) >> 39,  # PML4E
        (virtual_address & 0x0000007FC0000000) >> 30,  # PDPTE
        (virtual_address & 0x000000003FE00000) >> 21,  # PDE
        (virtual_address & 0x00000000001FF000) >> 12,  # PTE 
        (virtual_address & 0x0000000000000FFF)         # Page
        )


def page_miss(hypervisor: int, tables_list: list, address: int):
    """Funcion en caso de que haya un miss page"""
    indexes = get_offsets(address)
    try:
        pml4 = int(tables_list[indexes[0]].get(hex(hypervisor)), 16)
        pdpt = int(tables_list[indexes[1]].get(hex(pml4)), 16)
        pd = int(tables_list[indexes[2]].get(hex(pdpt)), 16)
        pt = int(tables_list[indexes[3]].get(hex(pd)), 16)
        pt = pt + indexes[4]
    except:
        print("Page Fault")
        quit() # Stops running the code
    return pt


def page_walk(guest_os: str, hypervisor: str, tables: csv.DictReader, virtual_address: str):
    # Convertirlos de strings a numeros
    guest_os = int(guest_os, 16)
    hypervisor = int(hypervisor, 16)
    virtual_address = int(virtual_address, 16)

    # Tupla de 5 valores que contiene los indices de pml4, pdpt, pd, pt y contiene el valor del offset
    # 0 = pml4_index, 1 = pdpt_index, 2 = pd_index, 3 = pt_index, 4 = offset 
    indexes = get_offsets(virtual_address)

    # Lista que contiene diccionarios
    # Un diccionario es un row del archivo csv
    # El key es el header de la columna y el value es el valor que este en esa posicion de la columna
    # Para entenderlo mejor:
    # count = 0
    # for i in tables_list:
    #     print("{} : {}".format(count, i))
    #     count += 1
    tables_list = list(tables)
    

    # Entra en los excepts cuando no se encuentra la tabla

    try:
        pml4 = int(tables_list[indexes[0]].get(hex(guest_os)), 16)
    except:
        pml4 = page_miss(hypervisor,  tables_list, guest_os)
    
    try:
        pdpt = int(tables_list[indexes[1]].get(hex(pml4)), 16)
    except:
        pdpt = page_miss(hypervisor, tables_list, pml4)
    
    try:
        pd = int(tables_list[indexes[2]].get(hex(pdpt)), 16)
    except:
        pd = page_miss(hypervisor, tables_list, pdpt)

    try:
        pt = int(tables_list[indexes[3]].get(hex(pd)), 16)
    except:
        # No estoy seguro de si esto ya seria un page fault
        # Pero lo dejare corriendo por siaca no es asi
        pt = page_miss(hypervisor, tables_list, pd)

    
    direccion_fisica = hex(pt + indexes[4])
    
    return direccion_fisica


def main():

    # Test 1: python .\mypagewalk.py 0x535385a4871e43d1 0x4e23af5972197578 ept_tables.csv 0x0000EF0123456789
    # Test 2: python .\mypagewalk.py 0x19073eeae45f123d 0x92a8945bf43d8e5e ept_tables2.csv 0xe8725a5c4b0e3d2c

    guest_os = sys.argv[1]
    hypervisor = sys.argv[2]
    ept_tables = sys.argv[3]
    virtual_address = sys.argv[4]

    tables = read_file(ept_tables)

    direccion_fisica = page_walk(guest_os, hypervisor, tables,  virtual_address)

    print(direccion_fisica)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        main()