# ==========================================
# Archivo: main.py
# Propósito: Punto de entrada principal
# ==========================================

import netflix
import disney
import pyfiglet

def main():
    banner = pyfiglet.figlet_format("LK CHECKER", font="slant")
    print(banner)
    print("=" * 50)
    print("\n1. Checker Netflix")
    print("2. Checker Disney") 
    print("3. Usar proxies")
    print("4. Sin proxies (Proxyless)")
    print("\nNota: Los resultados se guardarán en:")
    print("- proxies_validos.txt (proxies que funcionan)")
    print("- cuentas_validas.txt (cuentas verificadas)")
    
    opcion = input("\nSelecciona el modo (1-4): ")
    
    if opcion == "1":
        netflix.check_netflix()  # Cambiado de main() a check_netflix()
    elif opcion == "2":
        disney.check_disney()  # Cambiado de main() a check_disney()
    else:
        print("Opción inválida")
        return

if __name__ == "__main__":
    main()