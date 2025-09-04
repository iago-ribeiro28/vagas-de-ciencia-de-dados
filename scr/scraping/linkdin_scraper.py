""" é possivel dar um scraping do linkedin usando a URL 

https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?
keywords=""&location=Brasil&f_WT=2&geoId=106057199&position=1&start=0

f_WT=2
significar que é uma vaga remota

Start é a página, então essa é a pagina 0.

https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/4216342080?_l=pt_BR
"""
import logging
import pandas as pd
from bs4 import BeautifulSoup
import requests
import os
from datetime import datetime




class Scraping():
    def __init__(self):
        # Dando inicio na classe que vai ser responsável por fazer o Scraping do linkedin
        # Chama a função _setup_logging que vai ser usado para deixar registrado os scraps feitos
        self.headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36 Edg/137.0.0.0'}

        self._setup_logging()
        self.definindo_parametros()
        self.buscando_vagas()
        self.salvar_vagas()
    
    def definindo_parametros(self):
        """
        Aqui vai ser definido o que será coletado em cada uma das colunas
        Foi colocado dois dicionários, um que vai receber algumas informações gerais das vagas
        Outro que ira receber o Id para identificar de que vaga pertence e o Requisito que está sendo pedido pela vaga        
        """
        
        self.vagas = {
            'id': [],
            'modelo':[],
            'titulo':[],
            'tempo': [],
            'regiao': []
        }

        self.requisitos = {
            'id': [],
            'requisito': []
        }

        self.modelos = {1: 'Presencial',
           2: 'Remoto', 
           3: 'Hibrido'}
        
        self.keywords = {
            'Cientista de dados': 'Cientista%20de%20dados',
            'Analista de dados': 'Analista%20de%20dados',
            'Engenheiro de dados': 'Engenheiro%20de%20dados',
            'Arquiteto de dados': 'Arquiteto%20de%20dados',
            'Data Analyst': 'Data%20Analyst',
            'Data Engineer': 'Data%20Engineer',
            'Data Scientist': 'Data%20Scientist',
            'Analista de BI': 'Analista%20de%20BI',
            'Business Intelligence Analyst': 'Business%20Intelligence%20Analyst',
            'Machine Learning Engineer': 'Machine%20Learning%20Engineer',
            'Engenheiro de IA': 'Engenheiro%20de%20IA'
        }
    
    def _setup_logging(self):
        # configura a mensagem que vai ser passadas nos logs
        data = datetime.now().strftime("%d-%m-%Y")
        nome_log = f"Scrap - {data}"
        
        log_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'log')
        os.makedirs(log_dir, exist_ok=True)

        # Caminho completo para o arquivo de log
        log_file = os.path.join(log_dir, f"{nome_log}.log")

        logging.basicConfig(
            level=logging.INFO, 
            filename=log_file, 
            filemode='w',
            format="%(asctime)s - %(levelname)s - %(message)s"
        )
        
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def buscando_vagas(self):
        for keyword in self.keywords:
            self.logger.info(f'Buscando vagas para a palavra-chave: {keyword}')
            for modelo in self.modelos: 
                self.logger.info(f'Entrando no modelo {self.modelos[modelo]}:')
                paginas = 0
                parar = True
                while parar:
                    url = f'https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?geoId=106057199&keywords={self.keywords[keyword]}&f_WT={modelo}&position=3&start={paginas}'
                    response = requests.get(url, headers= self.headers)
                    page_html = response.text
                    soup = BeautifulSoup(page_html, features='html.parser')
                    divs = soup.find_all('div', class_='base-card')
                    travou = soup.find_all('script', type='text/javascript')
                    
                    if len(divs) == 0 and len(travou) == 0:
                        parar = False

                    elif len(travou) == 0:
                        for card in divs:
                            entity_urn = card.get('data-entity-urn')
                            
                            if entity_urn:  # Verificar se existe o atributo
                                id = entity_urn.split(':')[-1]
                                titulo = card.find('h3', class_='base-search-card__title').text.strip()
                                tempo_tag = card.find('time', class_='job-search-card__listdate--new')
                                if tempo_tag and tempo_tag.has_attr('datetime'):
                                    tempo = tempo_tag['datetime']
                                else:
                                    tempo_tag = card.find('time', class_='job-search-card__listdate')
                                    tempo = tempo_tag['datetime']
                                regiao = card.find('span', class_='job-search-card__location').text.strip()


                                self.vagas['id'].append(id)
                                self.vagas['titulo'].append(titulo)
                                self.vagas['modelo'].append(self.modelos.get(modelo))
                                self.vagas['tempo'].append(tempo)
                                self.vagas['regiao'].append(regiao)


                        self.logger.info(f'Capturado as vagas da página {paginas} do modelo {self.modelos[modelo]} com a palavra-chave {keyword} na seguinte url: {url}')
                        paginas = paginas + 10

    def salvar_vagas(self):
        vagas_novas = pd.DataFrame(self.vagas)
        vagas_antigas = pd.read_csv('vagas.csv')
        if not vagas_antigas.empty:
            vagas_novas = pd.concat([vagas_antigas, vagas_novas], ignore_index=True)
        vagas_novas = vagas_novas.drop_duplicates()
        
        self.logger.info(f'Foram adicionadas {vagas_novas.shape[0]} novas vagas.')
        vagas_novas.to_csv('dados/vagas.csv', index=False)
        self.logger.info('Vagas colocadas no arquivo vagas.csv')

if __name__ == "__main__":
    teste = Scraping()
