#Cuerpo principal de la funcion y donde se realiza el llamado a los agentes
from agentes import agente_math
from frontend import page, render_page, render_dashboard, render_historial




#Menu principal, donde se lleva a cabo la ejecucion de programas 
#Aqui se realizaría el llamado a agentes, modelos, frontend


def main():
    page()
    render_page(agente_math)



#Ejecucion del programa principal
if __name__ == "__main__":
    main()





