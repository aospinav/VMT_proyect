#!/usr/bin/env python3

import os
import glob
import csv
import re
from pathlib import Path


def juntar_archivos_terraform(directorio, archivo_salida="combined_terraform.txt"):
    """
    Junta todos los archivos .tf y .tfvars de un directorio en uno solo
    
    Args:
        directorio: Ruta del directorio a escanear
        archivo_salida: Nombre del archivo combinado de salida
    
    Returns:
        Path del archivo combinado
    """
    # Buscar todos los archivos .tf y .tfvars
    patron_tf = os.path.join(directorio, "*.tf")
    patron_tfvars = os.path.join(directorio, "*.tfvars")
    
    archivos = glob.glob(patron_tf) + glob.glob(patron_tfvars)
    
    if not archivos:
        print(f"No se encontraron archivos .tf o .tfvars en {directorio}")
        return None
    
    print(f"Encontrados {len(archivos)} archivos:")
    for archivo in archivos:
        print(f"  - {os.path.basename(archivo)}")
    
    # Combinar todos los archivos
    ruta_salida = os.path.join(directorio, archivo_salida)
    
    with open(ruta_salida, 'w', encoding='utf-8') as salida:
        for archivo in archivos:
            salida.write(f"\n# ===== Archivo: {os.path.basename(archivo)} =====\n\n")
            with open(archivo, 'r', encoding='utf-8') as f:
                contenido = f.read()
                salida.write(contenido)
                salida.write("\n\n")
    
    print(f"\nArchivos combinados en: {ruta_salida}")
    return ruta_salida


def extraer_caracteristicas(archivo_combinado):  
    resultados = []
    
    with open(archivo_combinado, 'r', encoding='utf-8') as f:
        lineas = f.readlines()
        
    for linea in lineas:
        linea_limpia = linea.strip()
        
        # Saltar líneas vacías o comentarios
        if not linea_limpia or linea_limpia.startswith('#'):
            continue
        
        dato = {}
        
        # Ejemplo: Detectar recursos de Terraform
        if linea_limpia.startswith('resource'):
            match = re.search(r'resource\s+"([^"]+)"\s+"([^"]+)"', linea_limpia)
            if match:
                dato['tipo'] = 'resource'
                dato['tipo_recurso'] = match.group(1)
                dato['nombre_recurso'] = match.group(2)
        
        # Ejemplo: Detectar variables
        elif linea_limpia.startswith('variable'):
            match = re.search(r'variable\s+"([^"]+)"', linea_limpia)
            if match:
                dato['tipo'] = 'variable'
                dato['nombre_variable'] = match.group(1)
        
        # Ejemplo: Detectar outputs
        elif linea_limpia.startswith('output'):
            match = re.search(r'output\s+"([^"]+)"', linea_limpia)
            if match:
                dato['tipo'] = 'output'
                dato['nombre_output'] = match.group(1)
        
        # Procesa líneas de variables en archivos .tfvars (ejemplo: variable_name = value)
        elif '=' in linea_limpia and not linea_limpia.startswith('{') and archivo_combinado.endswith('.tfvars'):
            partes = linea_limpia.split('=', 1)
            if len(partes) == 2:
                nombre_var = partes[0].strip()
                valor_var = partes[1].strip()
                dato[archivo_combinado] = f"{nombre_var} = {valor_var}"
        
        if dato:
            resultados.append(dato)
    
    print(f"Extraídas {len(resultados)} características")
    return resultados


def guardar_a_csv(resultados, archivo_csv, directorio="."):
    if not resultados:
        print("No hay resultados para guardar")
        return
    
    ruta_csv = os.path.join(directorio, archivo_csv)
    
    # Obtener todas las columnas posibles
    columnas = set()
    for dato in resultados:
        columnas.update(dato.keys())
    
    columnas = sorted(columnas)
    
    # Escribir CSV
    with open(ruta_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=columnas, quoting=csv.QUOTE_NONE, escapechar=' ')
        writer.writeheader()
        writer.writerows(resultados)
    
    print(f"\nResultados guardados en: {ruta_csv}")
    print(f"Columnas: {', '.join(columnas)}")


def main():
    # Configuración
    DIRECTORIO = "."  # Cambia esto a tu directorio
    ARCHIVO_COMBINADO = "combined_terraform.txt"
    ARCHIVO_CSV = "resultados.csv"
    
    print("=" * 60)
    print("Procesador de archivos Terraform")
    print("=" * 60)
    
    # Paso 1: extraer variables del archivo .tfvars
    resultados = extraer_caracteristicas("shared-services.tfvars")

    # Paso 2: juntar archivos .tf en uno solo
    
    archivo_combinado = juntar_archivos_terraform(DIRECTORIO, ARCHIVO_COMBINADO)
    
    if not archivo_combinado:
        return
    
    # Paso 2: Extraer características
    # resultados = extraer_caracteristicas(archivo_combinado)
    
    # Paso 3: Guardar a CSV
    guardar_a_csv(resultados, ARCHIVO_CSV, DIRECTORIO)
    
    print("\n" + "=" * 60)
    print("Proceso completado exitosamente")
    print("=" * 60)


if __name__ == "__main__":
    main()
