import pygame
import random
import sys

pygame.init()

# Размеры окна
WIDTH = 900
HEIGHT = 650
FPS = 60

# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
DARK_RED = (180, 0, 0)
GREEN = (0, 180, 0)
DARK_GREEN = (0, 130, 0)
BLUE = (50, 100, 255)
DARK_BLUE = (0, 0, 150)
GOLD = (255, 215, 0)
GRAY = (100, 100, 100)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (50, 50, 50)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("БЛЭКДЖЕК - 21")
clock = pygame.time.Clock()

# Шрифты
font_title = pygame.font.Font(None, 72)
font_large = pygame.font.Font(None, 48)
font_medium = pygame.font.Font(None, 36)
font_small = pygame.font.Font(None, 28)

# Значения карт
CARD_VALUES = {
    '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9, '10': 10,
    'В': 10, 'Д': 10, 'К': 10, 'Т': 11
}

# Масти и их цвета
SUITS = {'♥': 'RED', '♦': 'RED', '♣': 'BLACK', '♠': 'BLACK'}

# ==================== КАРТА ====================
class Card:
    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit
        self.value = CARD_VALUES[rank]
        self.color = SUITS[suit]
        
    def draw(self, screen, x, y, hidden=False):
        if hidden:
            pygame.draw.rect(screen, DARK_BLUE, (x, y, 70, 100))
            pygame.draw.rect(screen, BLUE, (x, y, 70, 100), 3)
            for i in range(0, 70, 10):
                for j in range(0, 100, 10):
                    pygame.draw.rect(screen, LIGHT_GRAY, (x + i, y + j, 4, 4))
        else:
            pygame.draw.rect(screen, WHITE, (x, y, 70, 100))
            pygame.draw.rect(screen, BLACK, (x, y, 70, 100), 2)
            
            rank_color = RED if self.color == 'RED' else BLACK
            rank_text = font_medium.render(self.rank, True, rank_color)
            screen.blit(rank_text, (x + 5, y + 5))
            
            suit_text = font_medium.render(self.suit, True, rank_color)
            screen.blit(suit_text, (x + 5, y + 35))
            
            screen.blit(rank_text, (x + 50, y + 75))
            screen.blit(suit_text, (x + 50, y + 85))
            
    def get_rect(self):
        return pygame.Rect(0, 0, 70, 100)

# ==================== КОЛОДА ====================
class Deck:
    def __init__(self):
        self.cards = []
        self.create_deck()
        
    def create_deck(self):
        self.cards = []
        ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'В', 'Д', 'К', 'Т']
        suits = ['♥', '♦', '♣', '♠']
        
        for suit in suits:
            for rank in ranks:
                self.cards.append(Card(rank, suit))
                
        random.shuffle(self.cards)
        
    def draw_card(self):
        if len(self.cards) == 0:
            self.create_deck()
        return self.cards.pop()
    
    def reset(self):
        self.create_deck()

# ==================== КНОПКИ ====================
class Button:
    def __init__(self, x, y, width, height, text, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.current_color = color
        self.is_hovered = False
        
    def update(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        self.current_color = self.hover_color if self.is_hovered else self.color
        
    def draw(self, screen):
        pygame.draw.rect(screen, self.current_color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 3)
        text = font_medium.render(self.text, True, WHITE)
        text_rect = text.get_rect(center=self.rect.center)
        screen.blit(text, text_rect)
        
    def is_clicked(self, mouse_pos, mouse_click):
        return self.rect.collidepoint(mouse_pos) and mouse_click

# ==================== ИГРА ====================
class Blackjack:
    def __init__(self):
        self.deck = Deck()
        self.player_hand = []
        self.dealer_hand = []
        self.player_score = 0
        self.dealer_score = 0
        self.money = 1000
        self.bet = 50
        self.game_over = False
        self.player_stood = False
        self.message = "Сделайте ставку и нажмите СДАЧА"
        self.winner = None
        self.game_state = "betting"
        self.buttons = self.create_buttons()
        
    def create_buttons(self):
        return {
            'deal': Button(100, 550, 120, 50, "СДАЧА", GREEN, DARK_GREEN),
            'hit': Button(250, 550, 120, 50, "ЕЩЁ", GREEN, DARK_GREEN),
            'stand': Button(400, 550, 120, 50, "ХВАТИТ", GREEN, DARK_GREEN),
            'double': Button(550, 550, 120, 50, "УДВОИТЬ", GREEN, DARK_GREEN),
            'reset': Button(700, 550, 120, 50, "ЗАНОВО", GREEN, DARK_GREEN),
            'bet_up': Button(680, 80, 40, 40, "+", BLUE, DARK_BLUE),
            'bet_down': Button(630, 80, 40, 40, "-", BLUE, DARK_BLUE)
        }
        
    def calculate_score(self, hand):
        score = 0
        aces = 0
        
        for card in hand:
            if card.rank == 'Т':
                aces += 1
            score += card.value
            
        while score > 21 and aces > 0:
            score -= 10
            aces -= 1
            
        return score
        
    def start_game(self):
        if self.bet > self.money:
            self.message = "Недостаточно денег!"
            return False
            
        self.deck.reset()
        self.player_hand = [self.deck.draw_card(), self.deck.draw_card()]
        self.dealer_hand = [self.deck.draw_card(), self.deck.draw_card()]
        self.player_score = self.calculate_score(self.player_hand)
        self.dealer_score = self.calculate_score([self.dealer_hand[0]])
        self.game_over = False
        self.player_stood = False
        self.winner = None
        self.game_state = "playing"
        self.money -= self.bet
        self.message = f"Ставка: ${self.bet}. Ваш ход!"
        
        if self.player_score == 21:
            self.player_stand()
            
        return True
        
    def player_hit(self):
        if self.game_state != "playing":
            return
            
        self.player_hand.append(self.deck.draw_card())
        self.player_score = self.calculate_score(self.player_hand)
        
        if self.player_score > 21:
            self.player_stand()
            
    def player_double(self):
        if self.game_state != "playing" or len(self.player_hand) != 2 or self.money < self.bet:
            return False
            
        self.money -= self.bet
        self.bet *= 2
        self.player_hit()
        self.player_stand()
        return True
        
    def player_stand(self):
        if self.game_state != "playing":
            return
            
        self.player_stood = True
        self.game_state = "dealer_turn"
        self.dealer_turn()
        
    def dealer_turn(self):
        while self.dealer_score < 17:
            self.dealer_hand.append(self.deck.draw_card())
            self.dealer_score = self.calculate_score(self.dealer_hand)
            
        self.determine_winner()
        
    def determine_winner(self):
        self.game_state = "game_over"
        
        if self.player_score > 21:
            self.winner = "dealer"
            self.message = "Перебор! Вы проиграли!"
        elif self.dealer_score > 21:
            self.winner = "player"
            self.money += self.bet * 2
            self.message = "У дилера перебор! Вы выиграли!"
        elif self.player_score > self.dealer_score:
            self.winner = "player"
            self.money += self.bet * 2
            self.message = "Вы выиграли!"
        elif self.dealer_score > self.player_score:
            self.winner = "dealer"
            self.message = "Дилер выиграл!"
        else:
            self.winner = "push"
            self.money += self.bet
            self.message = "Ничья! Ставка возвращена."
            
        if self.player_score == 21 and len(self.player_hand) == 2:
            self.message = "БЛЭКДЖЕК! +50% бонус!"
            self.money += int(self.bet * 0.5)
            
    def change_bet(self, delta):
        if self.game_state != "betting":
            return
        self.bet += delta
        if self.bet < 10:
            self.bet = 10
        if self.bet > self.money:
            self.bet = self.money
            
    def reset_game(self):
        self.__init__()
        
    def draw_hand(self, screen, hand, x, y, hide_first=False):
        for i, card in enumerate(hand):
            if hide_first and i == 0:
                card.draw(screen, x + i * 75, y, hidden=True)
            else:
                card.draw(screen, x + i * 75, y, hidden=False)
                
    def draw(self, screen):
        title_text = font_title.render("БЛЭКДЖЕК", True, GOLD)
        title_rect = title_text.get_rect(center=(WIDTH // 2, 50))
        screen.blit(title_text, title_rect)
        
        balance_text = font_medium.render(f"БАЛАНС: ${self.money}", True, WHITE)
        screen.blit(balance_text, (20, 20))
        
        bet_text = font_medium.render(f"СТАВКА: ${self.bet}", True, WHITE)
        screen.blit(bet_text, (20, 60))
        
        if self.game_state == "betting":
            self.buttons['bet_up'].draw(screen)
            self.buttons['bet_down'].draw(screen)
            
        dealer_text = font_large.render("ДИЛЕР", True, WHITE)
        screen.blit(dealer_text, (50, 150))
        
        if self.game_state == "playing":
            self.draw_hand(screen, self.dealer_hand, 50, 190, hide_first=True)
            if self.dealer_score > 0:
                score_text = font_medium.render(f"ОЧКИ: {self.dealer_score}?", True, LIGHT_GRAY)
                screen.blit(score_text, (50, 310))
        else:
            self.draw_hand(screen, self.dealer_hand, 50, 190, hide_first=False)
            score_text = font_medium.render(f"ОЧКИ: {self.dealer_score}", True, WHITE)
            screen.blit(score_text, (50, 310))
            
        pygame.draw.line(screen, WHITE, (50, 350), (WIDTH - 50, 350), 2)
        
        player_text = font_large.render("ИГРОК", True, WHITE)
        screen.blit(player_text, (50, 370))
        
        self.draw_hand(screen, self.player_hand, 50, 410, hide_first=False)
        score_text = font_medium.render(f"ОЧКИ: {self.player_score}", True, WHITE)
        screen.blit(score_text, (50, 530))
        
        msg_text = font_medium.render(self.message, True, GOLD)
        msg_rect = msg_text.get_rect(center=(WIDTH // 2, 620))
        screen.blit(msg_text, msg_rect)
        
        if self.game_state == "betting":
            self.buttons['deal'].draw(screen)
        elif self.game_state == "playing":
            self.buttons['hit'].draw(screen)
            self.buttons['stand'].draw(screen)
            if len(self.player_hand) == 2 and self.money >= self.bet:
                self.buttons['double'].draw(screen)
        else:
            self.buttons['reset'].draw(screen)
            
        if self.game_state == "betting":
            hint = font_small.render("Используйте +/- для изменения ставки", True, LIGHT_GRAY)
            screen.blit(hint, (WIDTH // 2 - 150, 590))
            
    def update(self, mouse_pos, mouse_click):
        for button in self.buttons.values():
            button.update(mouse_pos)
            
        if self.game_state == "betting":
            if self.buttons['bet_up'].is_clicked(mouse_pos, mouse_click):
                self.change_bet(10)
            if self.buttons['bet_down'].is_clicked(mouse_pos, mouse_click):
                self.change_bet(-10)
            if self.buttons['deal'].is_clicked(mouse_pos, mouse_click):
                self.start_game()
                
        elif self.game_state == "playing":
            if self.buttons['hit'].is_clicked(mouse_pos, mouse_click):
                self.player_hit()
            if self.buttons['stand'].is_clicked(mouse_pos, mouse_click):
                self.player_stand()
            if self.buttons['double'].is_clicked(mouse_pos, mouse_click):
                self.player_double()
                
        else:
            if self.buttons['reset'].is_clicked(mouse_pos, mouse_click):
                self.reset_game()

# ==================== ОСНОВНОЙ ЦИКЛ ====================
def main():
    game = Blackjack()
    running = True
    mouse_click = False
    
    while running:
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = False
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_click = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    game.reset_game()
                    
        game.update(mouse_pos, mouse_click)
        
        screen.fill(DARK_GREEN)
        game.draw(screen)
        
        pygame.display.flip()
        clock.tick(FPS)
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()