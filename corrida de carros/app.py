import pygame
import random
import sys
import math

# Inicialização
pygame.init()

# --- CONFIGURAÇÕES DA TELA ---
LARGURA = 600
ALTURA = 700
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Super Drive - Edição Ultra")

# --- PALETA DE CORES REALISTA ---
ASFALTO = (35, 37, 40)
GRAMA_ESCURA = (34, 76, 42)
GRAMA_CLARA = (46, 102, 57)
BRANCO_LINHA = (230, 230, 230)
AMARELO_LINHA = (240, 190, 40)
FAROL_COR = (255, 255, 200)

# Cores dos carros (Tons metálicos/esportivos)
COR_JOGADOR = (20, 100, 240)      # Azul Esportivo
COR_OBSTACULO = (210, 35, 35)     # Vermelho Ferrari
COR_NITRO = (0, 255, 130)         # Verde Neon

# --- CONFIGURAÇÕES TÉCNICAS ---
FPS = 60
relogio = pygame.time.Clock()

# --- SISTEMA DE PARTÍCULAS (FUMAÇA DO NITRO) ---
class Particula:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-1, 1)
        self.vy = random.uniform(2, 5)
        self.vida = 255
        self.tamanho = random.randint(4, 7)

    def atualizar(self):
        self.x += self.vx
        self.y += self.vy
        self.vida -= 15  # Desvanece rápido
        if self.tamanho > 0.5:
            self.tamanho -= 0.1

    def desenhar(self, superficie):
        if self.vida > 0:
            # Mistura de cores para o fogo/fumaça do nitro
            cor = (255, random.randint(100, 200), 0, self.vida)
            superficie_aux = pygame.Surface((self.tamanho*2, self.tamanho*2), pygame.SRCALPHA)
            pygame.draw.circle(superficie_aux, cor, (self.tamanho, self.tamanho), self.tamanho)
            superficie.blit(superficie_aux, (self.x - self.tamanho, self.y - self.tamanho))

# --- CLASSE DO CARRO JOGADOR ---
class CarroEsportivo:
    def __init__(self):
        self.w = 54
        self.h = 90
        self.x = LARGURA // 2 - self.w // 2
        self.y = ALTURA - self.h - 40
        self.vel_base = 7
        self.vel = self.vel_base

    def mover(self, teclas):
        # Movimentação suave com limites de pista
        if teclas[pygame.K_LEFT] and self.x > 90:
            self.x -= self.vel
        if teclas[pygame.K_RIGHT] and self.x < LARGURA - 90 - self.w:
            self.x += self.vel
            
        if teclas[pygame.K_SPACE]:
            self.vel = self.vel_base * 1.6
        else:
            self.vel = self.vel_base

    def desenhar(self, superficie, nitro_ativo):
        # 1. Sombra do Carro (Realismo de altura)
        sombra = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        sombra.fill((0, 0, 0, 80))
        superficie.blit(sombra, (self.x + 8, self.y + 8))

        # 2. Corpo Principal (Design Aerodinâmico)
        cor = (240, 200, 20) if nitro_ativo else COR_JOGADOR
        pygame.draw.rect(superficie, cor, (self.x, self.y, self.w, self.h), border_radius=8)
        
        # 3. Teto e Parabrisa (Efeito de Vidro)
        pygame.draw.rect(superficie, (20, 25, 30), (self.x + 6, self.y + 25, self.w - 12, 35), border_radius=4)
        pygame.draw.rect(superficie, (100, 150, 180), (self.x + 8, self.y + 28, self.w - 16, 12), border_radius=2) # Vidro Frontal
        pygame.draw.rect(superficie, (100, 150, 180), (self.x + 8, self.y + 50, self.w - 16, 6)) # Vidro Traseiro

        # 4. Faróis Dianteiros Xenon
        brilho_farol = FAROL_COR if not nitro_ativo else (0, 255, 255)
        pygame.draw.rect(superficie, brilho_farol, (self.x + 6, self.y, 10, 5), border_radius=2)
        pygame.draw.rect(superficie, brilho_farol, (self.x + self.w - 16, self.y, 10, 5), border_radius=2)

        # 5. Aerofólio Traseiro
        pygame.draw.rect(superficie, (10, 10, 10), (self.x - 4, self.y + self.h - 6, self.w + 8, 8), border_radius=2)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

# --- FUNÇÃO PRINCIPAL DO JOGO ---
def loop_jogo():
    jogador = CarroEsportivo()
    obstaculos = []
    itens_nitro = []
    particulas = []
    
    # Controle das Linhas da Estrada (Efeito de Movimento)
    linhas_estrada = [y for y in range(-100, ALTURA, 80)]
    
    pontos = 0
    velocidade_mundo = 6
    timer_obstaculo = 0
    timer_nitro = 0
    
    fonte_hud = pygame.font.SysFont("Segoe UI", 26, bold=True)
    fonte_gameover = pygame.font.SysFont("Segoe UI", 50, bold=True)
    
    jogando = True

    while jogando:
        relogio.tick(FPS)
        
        # Eventos
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        teclas = pygame.key.get_pressed()
        nitro_pressionado = teclas[pygame.K_SPACE]
        
        jogador.mover(teclas)
        
        # Ajuste de física baseado no Nitro
        modificador_velocidade = 2.0 if nitro_pressionado else 1.0
        vel_atual_cenario = velocidade_mundo * modificador_velocidade
        pontos += 2 if nitro_pressionado else 1

        # --- SISTEMA DE PARTÍCULAS (ESCAPAMENTO) ---
        if nitro_pressionado:
            # Solta partículas dos dois escapamentos traseiros
            particulas.append(Particula(jogador.x + 10, jogador.y + jogador.h))
            particulas.append(Particula(jogador.x + jogador.w - 10, jogador.y + jogador.h))

        # Atualiza partículas
        for p in particulas[:]:
            p.atualizar()
            if p.vida <= 0:
                particulas.remove(p)

        # --- SPAWN DE ELEMENTOS ---
        timer_obstaculo += 1 * modificador_velocidade
        timer_nitro += 1

        if timer_obstaculo >= 45:
            x_obs = random.randint(90, LARGURA - 90 - 54)
            obstaculos.append(pygame.Rect(x_obs, -100, 54, 90))
            timer_obstaculo = 0
            # Dificuldade progressiva
            if velocidade_mundo < 16 and pontos % 600 == 0:
                velocidade_mundo += 0.5

        if timer_nitro >= 200:
            x_nit = random.randint(120, LARGURA - 120 - 25)
            itens_nitro.append(pygame.Rect(x_nit, -50, 25, 25))
            timer_nitro = 0

        # --- DESENHO DO CENÁRIO (RENDERIZAÇÃO) ---
        # 1. Grama de fundo
        tela.fill(GRAMA_ESCURA)
        
        # 2. Pista de Asfalto com Zebras laterais
        pygame.draw.rect(tela, (200, 200, 200), (75, 0, LARGURA - 150, ALTURA)) # Base da zebra
        pygame.draw.rect(tela, ASFALTO, (85, 0, LARGURA - 170, ALTURA)) # Asfalto real

        # 3. Movimentação das Linhas da Estrada (Efeito de Velocidade)
        for i in range(len(linhas_estrada)):
            linhas_estrada[i] += vel_atual_cenario
            if lines_y := linhas_estrada[i] > ALTURA:
                linhas_estrada[i] = -80
            
            # Linhas Centrais Tracejadas
            pygame.draw.rect(tela, AMARELO_LINHA, (LARGURA // 2 - 4, linhas_estrada[i], 8, 40))
            
            # Linhas Laterais Contínuas (Ilusão de ótica de movimento nas zebras)
            cor_zebra = BRANCO_LINHA if (linhas_estrada[i] // 40) % 2 == 0 else (200, 30, 30)
            pygame.draw.rect(tela, cor_zebra, (75, linhas_estrada[i], 10, 40))
            pygame.draw.rect(tela, cor_zebra, (LARGURA - 85, linhas_estrada[i], 10, 40))

        # --- LOGICA E DESENHO DOS OBSTÁCULOS (CARROS LENTOS) ---
        for obs in obstaculos[:]:
            obs.y += vel_atual_cenario - 2 # Eles andam, mas são mais lentos que o mundo
            
            # Desenho realista do obstáculo
            pygame.draw.rect(tela, (0,0,0,70), (obs.x + 6, obs.y + 6, obs.width, obs.height), border_radius=8) # Sombra
            pygame.draw.rect(tela, COR_OBSTACULO, obs, border_radius=8) # Corpo
            pygame.draw.rect(tela, (20, 25, 30), (obs.x + 6, obs.y + 30, obs.width - 12, 35), border_radius=4) # Vidros
            pygame.draw.rect(tela, (255, 30, 30), (obs.x + 5, obs.y + obs.height - 5, 10, 4), border_radius=1) # Luz de freio esquerda
            pygame.draw.rect(tela, (255, 30, 30), (obs.x + obs.width - 15, obs.y + obs.height - 5, 10, 4), border_radius=1) # Luz de freio direita

            if obs.y > ALTURA:
                obstaculos.remove(obs)
                
            if jogador.get_rect().colliderect(obs):
                jogando = False # Colisão mecânica

        # --- LOGICA E DESENHO DOS ITENS DE NITRO ---
        for nit in itens_nitro[:]:
            nit.y += vel_atual_cenario
            
            # Desenha um vasilhame de nitro brilhante com efeito neon
            pygame.draw.rect(tela, COR_NITRO, nit, border_radius=5)
            pygame.draw.rect(tela, BRANCO_LINHA, (nit.x + 6, nit.y + 4, 13, 6)) # Detalhe do rótulo
            
            if nit.y > ALTURA:
                itens_nitro.remove(nit)
                
            if jogador.get_rect().colliderect(nit):
                pontos += 1000 # Recompensa alta
                itens_nitro.remove(nit)

        # Desenha as partículas de fumaça atrás do carro
        for p in particulas:
            p.desenhar(tela)

        # Desenha o jogador com os novos gráficos
        jogador.desenhar(tela, nitro_pressionado)

        # --- RENDERIZAR INTERFACE MODERNA (HUD) ---
        # Fundo semi-transparente para o placar
        s_hud = pygame.Surface((180, 50), pygame.SRCALPHA)
        s_hud.fill((0, 0, 0, 150))
        tela.blit(s_hud, (15, 15))
        
        txt_pontos = fonte_hud.render(f"SCORE: {pontos}", True, BRANCO_LINHA)
        tela.blit(txt_pontos, (25, 22))

        # Alerta visual de Velocidade Máxima / Nitro
        if nitro_pressionado:
            txt_nitro = fonte_hud.render("NITRO BOOST", True, COR_NITRO)
            tela.blit(txt_nitro, (LARGURA - 180, 22))

        pygame.display.flip()

    # --- TELA DE GAME OVER ESTILIZADA ---
    fundo_escuro = pygame.Surface((LARGURA, ALTURA))
    fundo_escuro.fill((10, 10, 15))
    tela.blit(fundo_escuro, (0, 0))
    
    t_game_over = fonte_gameover.render("CRASHED!", True, COR_OBSTACULO)
    t_pontos_finais = fonte_hud.render(f"PONTUAÇÃO TOTAL: {pontos}", True, BRANCO_LINHA)
    t_restart = fonte_hud.render("Pressione ESPAÇO para acelerar de novo", True, AMARELO_LINHA)

    tela.blit(t_game_over, (LARGURA // 2 - t_game_over.get_width() // 2, ALTURA // 3))
    tela.blit(t_pontos_finais, (LARGURA // 2 - t_pontos_finais.get_width() // 2, ALTURA // 2))
    tela.blit(t_restart, (LARGURA // 2 - t_restart.get_width() // 2, ALTURA // 1.6))
    pygame.display.flip()

    esperando = True
    while esperando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    loop_jogo()
                else:
                    pygame.quit()
                    sys.exit()

# Rodar o Jogo Remasterizado
loop_jogo()