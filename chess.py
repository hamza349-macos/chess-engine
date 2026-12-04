print("Hi! this was made by bekobekan784-ops on https://github.com, also the pygame-ce version is:")
import io
import math
import os
import random
import struct
import sys
import wave
import pygame

pygame.init()

# Board & UI settings
WIDTH, HEIGHT = 640, 640
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH // COLS

DARK_LIGHT_SQ = (60, 63, 76)
DARK_DARK_SQ = (32, 34, 42)
SELECTED_COLOR = (246, 246, 105, 130)
MOVE_DOT_COLOR = (30, 30, 30, 145)

PIECE_VALUES = {
    "p": 100,
    "n": 320,
    "b": 330,
    "r": 500,
    "q": 900,
    "k": 20000,
    "P": 100,
    "N": 320,
    "B": 330,
    "R": 500,
    "Q": 900,
    "K": 20000,
}

BOT_PROFILES = [
    {
        "id": "martin",
        "name": "MARTIN",
        "elo": 250,
        "accent": (120, 200, 145),
        "capture_mult": 4.0,
        "check_bonus": 8,
        "queen_bonus": 2,
        "center_mult": 1.5,
        "jitter": 95,
        "blunder_chance": 0.25,
    },
    {
        "id": "nelson",
        "name": "NELSON",
        "elo": 1300,
        "accent": (235, 110, 110),
        "capture_mult": 10.5,
        "check_bonus": 42,
        "queen_bonus": 28,
        "center_mult": 4.0,
        "jitter": 16,
        "blunder_chance": 0.04,
    },
    {
        "id": "antonio",
        "name": "ANTONIO",
        "elo": 1500,
        "accent": (140, 210, 255),
        "capture_mult": 10.0,
        "check_bonus": 24,
        "queen_bonus": 6,
        "center_mult": 5.0,
        "jitter": 12,
        "blunder_chance": 0.02,
    },
    {
        "id": "mittens",
        "name": "MITTENS",
        "elo": 3200,
        "accent": (245, 165, 85),
        "capture_mult": 13.0,
        "check_bonus": 55,
        "queen_bonus": 16,
        "center_mult": 7.0,
        "jitter": 4,
        "blunder_chance": 0.0,
    },
    {
        "id": "stockfish",
        "name": "STOCKFISH",
        "elo": 3200,
        "accent": (185, 155, 255),
        "capture_mult": 12.5,
        "check_bonus": 45,
        "queen_bonus": 10,
        "center_mult": 6.5,
        "jitter": 2,
        "blunder_chance": 0.0,
    },
]

WHITE_PALETTE = ["P", "R", "N", "B", "Q", "K"]
BLACK_PALETTE = ["p", "r", "n", "b", "q", "k"]

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess")
clock = pygame.time.Clock()

FONT_AVAILABLE = False
font = None
title_font = None
try:
  pygame.font.init()
  font = pygame.font.SysFont(None, 24)
  title_font = pygame.font.SysFont(None, 32)
  FONT_AVAILABLE = True
except (NotImplementedError, ImportError):
  FONT_AVAILABLE = False

START_BOARD = [
    ["r", "n", "b", "q", "k", "b", "n", "r"],
    ["p", "p", "p", "p", "p", "p", "p", "p"],
    [".", ".", ".", ".", ".", ".", ".", "."],
    [".", ".", ".", ".", ".", ".", ".", "."],
    [".", ".", ".", ".", ".", ".", ".", "."],
    [".", ".", ".", ".", ".", ".", ".", "."],
    ["P", "P", "P", "P", "P", "P", "P", "P"],
    ["R", "N", "B", "Q", "K", "B", "N", "R"],
]

PIECE_FILES = {
    "P": "wp.png",
    "R": "wr.png",
    "N": "wn.png",
    "B": "wb.png",
    "Q": "wq.png",
    "K": "wk.png",
    "p": "bp.png",
    "r": "br.png",
    "n": "bn.png",
    "b": "bb.png",
    "q": "bq.png",
    "k": "bk.png",
}

BITMAP_FONT = {
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "'": ["00110", "00100", "01000", "00000", "00000", "00000", "00000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "00110", "00110"],
    "/": ["00001", "00010", "00100", "01000", "10000", "00000", "00000"],
    ":": ["00000", "00110", "00110", "00000", "00110", "00110", "00000"],
    "[": ["01110", "01000", "01000", "01000", "01000", "01000", "01110"],
    "]": ["01110", "00010", "00010", "00010", "00010", "00010", "01110"],
    "|": ["00100", "00100", "00100", "00100", "00100", "00100", "00100"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _glyph_rows(ch):
  return BITMAP_FONT.get(ch.upper(), BITMAP_FONT[" "])


def text_width(text, large=False):
  if FONT_AVAILABLE:
    f = title_font if large else font
    if f is not None:
      return f.size(text)[0]
  scale = 3 if large else 2
  char_adv = 6 * scale
  return max(0, len(text) * char_adv - scale)


def draw_label(surface, text, pos, color=(240, 240, 245), large=False):
  if FONT_AVAILABLE:
    f = title_font if large else font
    if f is not None:
      surf = f.render(text, True, color)
      surface.blit(surf, pos)
      return surf.get_width(), surf.get_height()

  scale = 3 if large else 2
  char_adv = 6 * scale
  x0, y0 = pos

  for idx, ch in enumerate(text):
    gx = x0 + idx * char_adv
    rows = _glyph_rows(ch)
    for r_i, row_str in enumerate(rows):
      for c_i, bit in enumerate(row_str):
        if bit == "1":
          pygame.draw.rect(
              surface,
              color,
              (gx + c_i * scale, y0 + r_i * scale, scale, scale),
          )

  return text_width(text, large), 7 * scale


def _make_tone_wav(freqs, duration=0.09, volume=0.25, sample_rate=22050):
  buf = io.BytesIO()
  n_samples = int(sample_rate * duration)
  with wave.open(buf, "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(sample_rate)
    frames = bytearray()
    for i in range(n_samples):
      t = i / sample_rate
      env = min(1.0, (n_samples - i) / max(1, n_samples * 0.35))
      val = 0.0
      for idx, f in enumerate(freqs):
        part_t = t - idx * (duration / len(freqs))
        if part_t >= 0:
          val += math.sin(2 * math.pi * f * t) / len(freqs)
      sample = int(max(-32767, min(32767, val * env * volume * 32767)))
      frames.extend(struct.pack("<h", sample))
    wf.writeframes(bytes(frames))
  buf.seek(0)
  return buf


def load_sounds():
  mixer_ok = False
  try:
    if not pygame.mixer.get_init():
      pygame.mixer.init()
    mixer_ok = pygame.mixer.get_init() is not None
  except Exception:
    mixer_ok = False

  if not mixer_ok:
    return {}

  specs = {
      "move": ([520], 0.06, 0.22),
      "capture": ([310, 190], 0.10, 0.28),
      "check": ([780, 620, 780], 0.14, 0.26),
      "notify": ([660, 880], 0.09, 0.20),
  }
  sounds = {}
  for name, (freqs, dur, vol) in specs.items():
    wav_path = os.path.join(BASE_DIR, f"{name}.wav")
    try:
      if os.path.exists(wav_path):
        sounds[name] = pygame.mixer.Sound(wav_path)
      else:
        sounds[name] = pygame.mixer.Sound(_make_tone_wav(freqs, dur, vol))
    except Exception:
      pass
  return sounds


def play_sound(sounds, name, enabled):
  if enabled and name in sounds:
    try:
      sounds[name].play()
    except Exception:
      pass


def is_white(piece):
  return piece.isupper()


def same_side(a, b):
  if a == "." or b == ".":
    return False
  return a.isupper() == b.isupper()


def in_bounds(r, c):
  return 0 <= r < ROWS and 0 <= c < COLS


def load_board_image():
  path = os.path.join(BASE_DIR, "brown.png")
  if os.path.exists(path):
    img = pygame.image.load(path).convert()
    return pygame.transform.smoothscale(img, (WIDTH, HEIGHT))
  return None


def load_pieces():
  images = {}
  for code, filename in PIECE_FILES.items():
    path = os.path.join(BASE_DIR, filename)
    img = pygame.image.load(path).convert_alpha()
    images[code] = pygame.transform.smoothscale(
        img, (SQUARE_SIZE, SQUARE_SIZE)
    )
  return images


def _render_custom_bot_face(profile, size):
  surf = pygame.Surface((size, size), pygame.SRCALPHA)
  accent = profile["accent"]
  pygame.draw.rect(surf, (38, 42, 54), (1, 1, size - 2, size - 2), border_radius=8)
  pygame.draw.rect(surf, accent, (1, 1, size - 2, size - 2), width=2, border_radius=8)

  bot_id = profile["id"]
  if bot_id == "mittens":
    # Cat ears
    pygame.draw.polygon(
        surf,
        accent,
        [(5, 10), (10, 2), (14, 9)],
    )
    pygame.draw.polygon(
        surf,
        accent,
        [(size - 5, 10), (size - 10, 2), (size - 14, 9)],
    )

  eye_y = int(size * 0.42)
  lx = int(size * 0.34)
  rx = int(size * 0.66)
  pygame.draw.circle(surf, accent, (lx, eye_y), max(2, size // 11))
  pygame.draw.circle(surf, accent, (rx, eye_y), max(2, size // 11))

  if bot_id in ("nelson", "mittens", "stockfish"):
    # Fierce angled brows
    pygame.draw.line(surf, (255, 255, 255), (lx - 4, eye_y - 6), (lx + 3, eye_y - 3), 2)
    pygame.draw.line(surf, (255, 255, 255), (rx + 4, eye_y - 6), (rx - 3, eye_y - 3), 2)

  mouth_y = int(size * 0.68)
  if bot_id == "martin":
    pygame.draw.arc(
        surf,
        (240, 245, 250),
        (size // 4, mouth_y - 4, size // 2, max(6, size // 4)),
        math.pi,
        2 * math.pi,
        2,
    )
  else:
    pygame.draw.line(
        surf,
        (240, 245, 250),
        (size // 3, mouth_y),
        (2 * size // 3, mouth_y),
        2,
    )
  return surf


def load_bot_avatars(size=32):
  fallback_path = None
  for name in ("bot.png", "ai.png", "robot.png"):
    p = os.path.join(BASE_DIR, name)
    if os.path.exists(p):
      fallback_path = p
      break

  avatars = {}
  for prof in BOT_PROFILES:
    bot_id = prof["id"]
    img = None
    for candidate in (f"{bot_id}.png", f"bot_{bot_id}.png"):
      p = os.path.join(BASE_DIR, candidate)
      if os.path.exists(p):
        img = pygame.image.load(p).convert_alpha()
        break
    if img is None and fallback_path is not None:
      img = pygame.image.load(fallback_path).convert_alpha()
    if img is not None:
      avatars[bot_id] = pygame.transform.smoothscale(img, (size, size))
    else:
      avatars[bot_id] = _render_custom_bot_face(prof, size)
  return avatars


def default_castling_rights(board=None):
  rights = {"WK": False, "WQ": False, "BK": False, "BQ": False}
  if board is None:
    return {"WK": True, "WQ": True, "BK": True, "BQ": True}
  if board[7][4] == "K":
    if board[7][7] == "R":
      rights["WK"] = True
    if board[7][0] == "R":
      rights["WQ"] = True
  if board[0][4] == "k":
    if board[0][7] == "r":
      rights["BK"] = True
    if board[0][0] == "r":
      rights["BQ"] = True
  return rights


def find_king(board, white_turn):
  target = "K" if white_turn else "k"
  for r in range(ROWS):
    for c in range(COLS):
      if board[r][c] == target:
        return (r, c)
  return None


def both_kings_present(board):
  return find_king(board, True) is not None and find_king(board, False) is not None


def is_square_attacked(board, target_r, target_c, by_white):
  pawn = "P" if by_white else "p"
  pawn_dir = 1 if by_white else -1
  for dc in (-1, 1):
    r, c = target_r + pawn_dir, target_c + dc
    if in_bounds(r, c) and board[r][c] == pawn:
      return True

  knight = "N" if by_white else "n"
  for dr, dc in (
      (-2, -1),
      (-2, 1),
      (-1, -2),
      (-1, 2),
      (1, -2),
      (1, 2),
      (2, -1),
      (2, 1),
  ):
    r, c = target_r + dr, target_c + dc
    if in_bounds(r, c) and board[r][c] == knight:
      return True

  king = "K" if by_white else "k"
  for dr in (-1, 0, 1):
    for dc in (-1, 0, 1):
      if dr == 0 and dc == 0:
        continue
      r, c = target_r + dr, target_c + dc
      if in_bounds(r, c) and board[r][c] == king:
        return True

  straight_enemies = {"R", "Q"} if by_white else {"r", "q"}
  for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
    r, c = target_r + dr, target_c + dc
    while in_bounds(r, c):
      piece = board[r][c]
      if piece != ".":
        if piece in straight_enemies:
          return True
        break
      r += dr
      c += dc

  diag_enemies = {"B", "Q"} if by_white else {"b", "q"}
  for dr, dc in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    r, c = target_r + dr, target_c + dc
    while in_bounds(r, c):
      piece = board[r][c]
      if piece != ".":
        if piece in diag_enemies:
          return True
        break
      r += dr
      c += dc

  return False


def in_check(board, white_turn):
  king_pos = find_king(board, white_turn)
  if not king_pos:
    return False
  return is_square_attacked(board, king_pos[0], king_pos[1], not white_turn)


def is_en_passant_move(board, sr, sc, nr, nc, en_passant):
  if en_passant is None:
    return False
  piece = board[sr][sc]
  if piece.lower() != "p":
    return False
  return (nr, nc) == en_passant and abs(nc - sc) == 1 and board[nr][nc] == "."


def is_castling_move(board, sr, sc, nr, nc):
  piece = board[sr][sc]
  if piece.lower() != "k":
    return False
  return sr == nr and abs(nc - sc) == 2


def pseudo_legal_moves(board, r, c, en_passant=None, castling_rights=None):
  piece = board[r][c]
  if piece == ".":
    return []

  moves = []
  white = is_white(piece)
  ptype = piece.lower()
  rights = castling_rights or {}

  if ptype == "p":
    step = -1 if white else 1
    start_row = 6 if white else 1
    nr = r + step
    if in_bounds(nr, c) and board[nr][c] == ".":
      moves.append((nr, c))
      nr2 = r + 2 * step
      if r == start_row and board[nr2][c] == ".":
        moves.append((nr2, c))
    for dc in (-1, 1):
      nc = c + dc
      if not in_bounds(nr, nc):
        continue
      if board[nr][nc] != "." and not same_side(piece, board[nr][nc]):
        moves.append((nr, nc))
      elif en_passant == (nr, nc):
        cap_r = r
        enemy_pawn = "p" if white else "P"
        if in_bounds(cap_r, nc) and board[cap_r][nc] == enemy_pawn:
          moves.append((nr, nc))

  elif ptype == "n":
    for dr, dc in (
        (-2, -1),
        (-2, 1),
        (-1, -2),
        (-1, 2),
        (1, -2),
        (1, 2),
        (2, -1),
        (2, 1),
    ):
      nr, nc = r + dr, c + dc
      if in_bounds(nr, nc) and not same_side(piece, board[nr][nc]):
        moves.append((nr, nc))

  elif ptype == "k":
    for dr in (-1, 0, 1):
      for dc in (-1, 0, 1):
        if dr == 0 and dc == 0:
          continue
        nr, nc = r + dr, c + dc
        if in_bounds(nr, nc) and not same_side(piece, board[nr][nc]):
          moves.append((nr, nc))

    home_r = 7 if white else 0
    king_char = "K" if white else "k"
    rook_char = "R" if white else "r"
    k_side_key = "WK" if white else "BK"
    q_side_key = "WQ" if white else "BQ"

    if (
        (r, c) == (home_r, 4)
        and board[home_r][4] == king_char
        and not is_square_attacked(board, home_r, 4, not white)
    ):
      if (
          rights.get(k_side_key)
          and board[home_r][7] == rook_char
          and board[home_r][5] == "."
          and board[home_r][6] == "."
          and not is_square_attacked(board, home_r, 5, not white)
          and not is_square_attacked(board, home_r, 6, not white)
      ):
        moves.append((home_r, 6))

      if (
          rights.get(q_side_key)
          and board[home_r][0] == rook_char
          and board[home_r][1] == "."
          and board[home_r][2] == "."
          and board[home_r][3] == "."
          and not is_square_attacked(board, home_r, 3, not white)
          and not is_square_attacked(board, home_r, 2, not white)
      ):
        moves.append((home_r, 2))

  else:
    directions = []
    if ptype in ("r", "q"):
      directions.extend([(-1, 0), (1, 0), (0, -1), (0, 1)])
    if ptype in ("b", "q"):
      directions.extend([(-1, -1), (-1, 1), (1, -1), (1, 1)])
    for dr, dc in directions:
      nr, nc = r + dr, c + dc
      while in_bounds(nr, nc):
        target = board[nr][nc]
        if target == ".":
          moves.append((nr, nc))
        else:
          if not same_side(piece, target):
            moves.append((nr, nc))
          break
        nr += dr
        nc += dc

  return moves


def _update_castling_rights(rights, sr, sc, nr, nc, moving, captured):
  next_rights = dict(rights)
  if moving == "K":
    next_rights["WK"] = False
    next_rights["WQ"] = False
  elif moving == "k":
    next_rights["BK"] = False
    next_rights["BQ"] = False

  if (sr, sc) == (7, 7) or (nr, nc) == (7, 7):
    next_rights["WK"] = False
  if (sr, sc) == (7, 0) or (nr, nc) == (7, 0):
    next_rights["WQ"] = False
  if (sr, sc) == (0, 7) or (nr, nc) == (0, 7):
    next_rights["BK"] = False
  if (sr, sc) == (0, 0) or (nr, nc) == (0, 0):
    next_rights["BQ"] = False

  if captured == "R" and (nr, nc) == (7, 7):
    next_rights["WK"] = False
  elif captured == "R" and (nr, nc) == (7, 0):
    next_rights["WQ"] = False
  elif captured == "r" and (nr, nc) == (0, 7):
    next_rights["BK"] = False
  elif captured == "r" and (nr, nc) == (0, 0):
    next_rights["BQ"] = False

  return next_rights


def apply_move(
    board,
    sr,
    sc,
    nr,
    nc,
    en_passant=None,
    promo_choice="Q",
    castling_rights=None,
):
  sim = [row[:] for row in board]
  moving = sim[sr][sc]
  captured_piece = sim[nr][nc]
  was_ep = is_en_passant_move(board, sr, sc, nr, nc, en_passant)
  was_castle = is_castling_move(board, sr, sc, nr, nc)

  if was_ep:
    cap_r = sr
    captured_piece = sim[cap_r][nc]
    sim[cap_r][nc] = "."

  sim[nr][nc] = moving
  sim[sr][sc] = "."

  if was_castle:
    if nc == 6:
      sim[nr][5] = sim[nr][7]
      sim[nr][7] = "."
    elif nc == 2:
      sim[nr][3] = sim[nr][0]
      sim[nr][0] = "."

  next_ep = None
  if moving.lower() == "p" and abs(nr - sr) == 2:
    next_ep = ((sr + nr) // 2, sc)

  promoted = False
  if moving == "P" and nr == 0:
    sim[nr][nc] = promo_choice.upper()
    promoted = True
  elif moving == "p" and nr == 7:
    sim[nr][nc] = promo_choice.lower()
    promoted = True

  next_rights = _update_castling_rights(
      castling_rights or {}, sr, sc, nr, nc, moving, captured_piece
  )
  did_capture = (captured_piece != ".") or was_ep
  return sim, next_ep, did_capture, promoted, next_rights


def get_legal_moves(board, r, c, en_passant=None, castling_rights=None):
  piece = board[r][c]
  if piece == ".":
    return []

  white = is_white(piece)
  legal = []
  for nr, nc in pseudo_legal_moves(board, r, c, en_passant, castling_rights):
    sim, _, _, _, _ = apply_move(
        board, r, c, nr, nc, en_passant, "Q", castling_rights
    )
    if not in_check(sim, white):
      legal.append((nr, nc))
  return legal


def has_any_legal_move(board, white_turn, en_passant=None, castling_rights=None):
  for r in range(ROWS):
    for c in range(COLS):
      piece = board[r][c]
      if piece != "." and is_white(piece) == white_turn:
        if get_legal_moves(board, r, c, en_passant, castling_rights):
          return True
  return False


def choose_bot_move(
    board, bot_is_white, en_passant=None, castling_rights=None, profile=None
):
  prof = profile or BOT_PROFILES[2]
  all_moves = []
  candidates = []

  for r in range(ROWS):
    for c in range(COLS):
      piece = board[r][c]
      if piece != "." and is_white(piece) == bot_is_white:
        for nr, nc in get_legal_moves(
            board, r, c, en_passant, castling_rights
        ):
          all_moves.append(((r, c), (nr, nc)))
          was_ep = is_en_passant_move(board, r, c, nr, nc, en_passant)
          was_castle = is_castling_move(board, r, c, nr, nc)
          target = (
              "p"
              if (was_ep and bot_is_white)
              else ("P" if was_ep else board[nr][nc])
          )
          score = (PIECE_VALUES.get(target, 0) / 100.0) * prof["capture_mult"]
          if was_ep:
            score += 35
          if was_castle:
            score += 32
          if piece.lower() == "q":
            score += prof["queen_bonus"]

          center_dist = abs(3.5 - nr) + abs(3.5 - nc)
          score += (7.0 - center_dist) * prof["center_mult"]

          sim, _, _, _, _ = apply_move(
              board, r, c, nr, nc, en_passant, "Q", castling_rights
          )
          if in_check(sim, not bot_is_white):
            score += prof["check_bonus"]

          score += random.uniform(0, prof["jitter"])
          candidates.append((score, (r, c), (nr, nc)))

  if not candidates:
    return None

  if all_moves and random.random() < prof.get("blunder_chance", 0.0):
    return random.choice(all_moves)

  candidates.sort(key=lambda item: item[0], reverse=True)
  top_score = candidates[0][0]
  spread = max(4.0, prof["jitter"] * 0.45)
  best_pool = [m for m in candidates if m[0] >= top_score - spread]
  _, src, dst = random.choice(best_pool)
  return src, dst


def screen_to_board(pos, flipped):
  x, y = pos
  c = x // SQUARE_SIZE
  r = y // SQUARE_SIZE
  if not in_bounds(r, c):
    return None
  if flipped:
    return (ROWS - 1 - r, COLS - 1 - c)
  return (r, c)


def board_to_screen(r, c, flipped):
  sr, sc = (ROWS - 1 - r, COLS - 1 - c) if flipped else (r, c)
  return (sc * SQUARE_SIZE, sr * SQUARE_SIZE)


def draw_board(surface, board_img, use_brown_img, flipped):
  if use_brown_img and board_img is not None:
    surf = pygame.transform.rotate(board_img, 180) if flipped else board_img
    surface.blit(surf, (0, 0))
  else:
    for sr in range(ROWS):
      for sc in range(COLS):
        color = DARK_LIGHT_SQ if (sr + sc) % 2 == 0 else DARK_DARK_SQ
        pygame.draw.rect(
            surface,
            color,
            (sc * SQUARE_SIZE, sr * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE),
        )


def draw_highlights(surface, selected, legal_moves, show_legal, flipped):
  overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
  if selected is not None:
    sx, sy = board_to_screen(selected[0], selected[1], flipped)
    pygame.draw.rect(
        overlay, SELECTED_COLOR, (sx, sy, SQUARE_SIZE, SQUARE_SIZE)
    )
  if show_legal and selected is not None:
    for mr, mc in legal_moves:
      mx, my = board_to_screen(mr, mc, flipped)
      cx = mx + SQUARE_SIZE // 2
      cy = my + SQUARE_SIZE // 2
      pygame.draw.circle(overlay, MOVE_DOT_COLOR, (cx, cy), SQUARE_SIZE // 6)
  surface.blit(overlay, (0, 0))


def draw_pieces(surface, board, images, flipped):
  for r in range(ROWS):
    for c in range(COLS):
      piece = board[r][c]
      if piece != ".":
        sx, sy = board_to_screen(r, c, flipped)
        surface.blit(images[piece], (sx, sy))


def get_top_bar_rects(info, show_bot_card):
  bar_h = 34
  pad = 10
  settings_w = 96
  modes_w = 114
  gap = 8

  settings_btn = pygame.Rect(WIDTH - pad - settings_w, pad, settings_w, bar_h)
  modes_btn = pygame.Rect(settings_btn.x - gap - modes_w, pad, modes_w, bar_h)

  right_limit = modes_btn.x - gap
  bot_card = None
  if show_bot_card:
    bot_card_w = 88
    bot_card = pygame.Rect(right_limit - bot_card_w, pad, bot_card_w, bar_h)
    right_limit = bot_card.x - gap

  avail_w = max(80, right_limit - pad - 6)
  pill_w = min(avail_w, text_width(info) + 22)
  pill = pygame.Rect(pad, pad, pill_w, bar_h)
  return pill, bot_card, modes_btn, settings_btn


def draw_top_bar(
    surface,
    game_mode,
    bot_side,
    white_turn,
    status_text,
    bot_profile,
    bot_avatars,
):
  mode_tag = {"standard": "2P", "bot": "BOT", "custom": "CUST"}[game_mode]
  turn_label = "WHITE" if white_turn else "BLACK"
  info = f"{mode_tag} | {turn_label}"
  if status_text:
    info += f" | {status_text}"

  show_bot = game_mode == "bot"
  pill, bot_card, modes_btn, settings_btn = get_top_bar_rects(info, show_bot)

  pygame.draw.rect(surface, (24, 26, 32), pill, border_radius=8)
  pygame.draw.rect(surface, (90, 95, 110), pill, width=1, border_radius=8)
  draw_label(surface, info, (pill.x + 10, pill.y + 10))

  if bot_card is not None:
    accent = bot_profile["accent"]
    pygame.draw.rect(surface, (24, 26, 32), bot_card, border_radius=8)
    pygame.draw.rect(surface, accent, bot_card, width=1, border_radius=8)
    av_size = 24
    av_img = bot_avatars.get(bot_profile["id"])
    if av_img is not None:
      scaled_bot = pygame.transform.smoothscale(av_img, (av_size, av_size))
      surface.blit(scaled_bot, (bot_card.x + 6, bot_card.y + 5))
    side_ch = "W" if bot_side == "white" else "B"
    draw_label(
        surface,
        f"{bot_profile['name'][:3]}:{side_ch}",
        (bot_card.x + 34, bot_card.y + 10),
        accent,
    )

  pygame.draw.rect(surface, (24, 26, 32), modes_btn, border_radius=8)
  pygame.draw.rect(surface, (120, 126, 145), modes_btn, width=1, border_radius=8)
  draw_label(surface, "MODES [M]", (modes_btn.x + 9, modes_btn.y + 10))

  pygame.draw.rect(surface, (24, 26, 32), settings_btn, border_radius=8)
  pygame.draw.rect(surface, (120, 126, 145), settings_btn, width=1, border_radius=8)
  draw_label(surface, "SET [S]", (settings_btn.x + 11, settings_btn.y + 10))

  return modes_btn, settings_btn


def draw_promotion_modal(surface, for_white, piece_images):
  dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
  dim.fill((0, 0, 0, 170))
  surface.blit(dim, (0, 0))

  panel = pygame.Rect(110, 220, 420, 190)
  pygame.draw.rect(surface, (30, 33, 41), panel, border_radius=14)
  pygame.draw.rect(surface, (140, 210, 255), panel, width=2, border_radius=14)
  draw_label(
      surface,
      "PROMOTE TO",
      (panel.x + 24, panel.y + 20),
      (255, 255, 255),
      large=True,
  )

  choices = ["Q", "R", "B", "N"] if for_white else ["q", "r", "b", "n"]
  rects = {}
  box_w = 78
  box_h = 84
  gap = 16
  total_w = 4 * box_w + 3 * gap
  start_x = panel.x + (panel.width - total_w) // 2
  y = panel.y + 74

  for idx, code in enumerate(choices):
    bx = start_x + idx * (box_w + gap)
    r_box = pygame.Rect(bx, y, box_w, box_h)
    pygame.draw.rect(surface, (46, 51, 64), r_box, border_radius=10)
    pygame.draw.rect(surface, (110, 118, 140), r_box, width=1, border_radius=10)
    mini = pygame.transform.smoothscale(piece_images[code], (52, 52))
    surface.blit(mini, (r_box.x + (box_w - 52) // 2, r_box.y + 6))
    key_ch = code.upper()
    draw_label(
        surface,
        key_ch,
        (r_box.x + box_w // 2 - 6, r_box.bottom - 20),
        (140, 210, 255),
    )
    rects[code.upper()] = r_box

  return rects


def draw_custom_editor_ui(surface, brush, piece_images, bot_avatar, bot_enabled):
  dock = pygame.Rect(10, HEIGHT - 96, WIDTH - 20, 86)
  pygame.draw.rect(surface, (24, 26, 32), dock, border_radius=10)
  pygame.draw.rect(surface, (110, 116, 136), dock, width=2, border_radius=10)

  rects = {}

  slot_size = 32
  x = dock.x + 12
  y_top = dock.y + 8
  for code in WHITE_PALETTE:
    r_slot = pygame.Rect(x, y_top, slot_size, slot_size)
    sel = code == brush
    pygame.draw.rect(
        surface, (68, 76, 98) if sel else (42, 46, 56), r_slot, border_radius=6
    )
    pygame.draw.rect(
        surface,
        (246, 246, 105) if sel else (85, 90, 108),
        r_slot,
        width=2 if sel else 1,
        border_radius=6,
    )
    mini = pygame.transform.smoothscale(
        piece_images[code], (slot_size - 6, slot_size - 6)
    )
    surface.blit(mini, (r_slot.x + 3, r_slot.y + 3))
    rects[f"brush_{code}"] = r_slot
    x += slot_size + 4

  x += 12
  for code in BLACK_PALETTE:
    r_slot = pygame.Rect(x, y_top, slot_size, slot_size)
    sel = code == brush
    pygame.draw.rect(
        surface, (68, 76, 98) if sel else (42, 46, 56), r_slot, border_radius=6
    )
    pygame.draw.rect(
        surface,
        (246, 246, 105) if sel else (85, 90, 108),
        r_slot,
        width=2 if sel else 1,
        border_radius=6,
    )
    mini = pygame.transform.smoothscale(
        piece_images[code], (slot_size - 6, slot_size - 6)
    )
    surface.blit(mini, (r_slot.x + 3, r_slot.y + 3))
    rects[f"brush_{code}"] = r_slot
    x += slot_size + 4

  y_bot = dock.y + 46
  erase_btn = pygame.Rect(dock.x + 12, y_bot, 92, 30)
  er_sel = brush == "."
  pygame.draw.rect(
      surface, (115, 48, 48) if er_sel else (46, 49, 60), erase_btn, border_radius=6
  )
  pygame.draw.rect(
      surface,
      (246, 246, 105) if er_sel else (95, 100, 118),
      erase_btn,
      width=2 if er_sel else 1,
      border_radius=6,
  )
  draw_label(
      surface, "ERASE", (erase_btn.x + 12, erase_btn.y + 8), (255, 235, 235)
  )
  rects["brush_."] = erase_btn

  clear_btn = pygame.Rect(erase_btn.right + 10, y_bot, 92, 30)
  pygame.draw.rect(surface, (52, 56, 68), clear_btn, border_radius=6)
  pygame.draw.rect(surface, (115, 122, 142), clear_btn, width=1, border_radius=6)
  draw_label(
      surface, "CLEAR", (clear_btn.x + 14, clear_btn.y + 8), (235, 238, 245)
  )
  rects["clear_custom"] = clear_btn

  start_btn = pygame.Rect(dock.right - 118, y_bot, 108, 30)
  pygame.draw.rect(surface, (46, 125, 78), start_btn, border_radius=6)
  pygame.draw.rect(surface, (150, 240, 180), start_btn, width=1, border_radius=6)
  draw_label(
      surface, "START", (start_btn.x + 22, start_btn.y + 8), (255, 255, 255)
  )
  rects["start_custom"] = start_btn

  if bot_enabled and bot_avatar is not None:
    av = pygame.transform.smoothscale(bot_avatar, (30, 30))
    surface.blit(av, (start_btn.x - 38, y_bot))

  return rects


def draw_mode_modal(surface, game_mode, bot_side, bot_profile, bot_avatars):
  dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
  dim.fill((0, 0, 0, 175))
  surface.blit(dim, (0, 0))

  panel = pygame.Rect(70, 82, 500, 475)
  pygame.draw.rect(surface, (30, 33, 41), panel, border_radius=14)
  pygame.draw.rect(surface, (110, 116, 136), panel, width=2, border_radius=14)
  draw_label(
      surface,
      "MODES & BOTS",
      (panel.x + 22, panel.y + 18),
      (255, 255, 255),
      large=True,
  )

  av_img = bot_avatars.get(bot_profile["id"])
  if av_img is not None:
    av = pygame.transform.smoothscale(av_img, (42, 42))
    surface.blit(av, (panel.right - 64, panel.y + 14))

  rects = {}
  y = panel.y + 70
  top_rows = [
      ("standard", "STANDARD 2P", "ON" if game_mode == "standard" else "PLAY"),
      ("bot", "BOT MATCH", "ON" if game_mode == "bot" else "PLAY"),
      ("bot_side", "BOT SIDE", "WHITE" if bot_side == "white" else "BLACK"),
  ]
  for key, label, val in top_rows:
    row_rect = pygame.Rect(panel.x + 22, y, panel.width - 44, 42)
    is_active = key == game_mode
    fill = (52, 64, 88) if is_active else (44, 48, 59)
    border = (140, 210, 255) if is_active else (78, 84, 102)
    pygame.draw.rect(surface, fill, row_rect, border_radius=8)
    pygame.draw.rect(
        surface, border, row_rect, width=2 if is_active else 1, border_radius=8
    )
    draw_label(
        surface, label, (row_rect.x + 14, row_rect.y + 14), (235, 238, 245)
    )
    val_x = row_rect.right - text_width(val) - 14
    draw_label(
        surface, val, (val_x, row_rect.y + 14), (140, 210, 255)
    )
    rects[key] = row_rect
    y += 50

  # Chess.com-style bot personality cards
  draw_label(
      surface,
      f"CHESS.COM BOTS ({bot_profile['name']} {bot_profile['elo']})",
      (panel.x + 22, y + 6),
      bot_profile["accent"],
  )
  y += 28
  card_w = (panel.width - 44 - 4 * 6) // 5
  card_h = 74
  for idx, prof in enumerate(BOT_PROFILES):
    cx = panel.x + 22 + idx * (card_w + 6)
    c_rect = pygame.Rect(cx, y, card_w, card_h)
    sel = prof["id"] == bot_profile["id"]
    pygame.draw.rect(
        surface, (56, 62, 78) if sel else (42, 46, 56), c_rect, border_radius=8
    )
    pygame.draw.rect(
        surface,
        prof["accent"] if sel else (82, 88, 106),
        c_rect,
        width=2 if sel else 1,
        border_radius=8,
    )
    p_av = bot_avatars.get(prof["id"])
    if p_av is not None:
      mini_av = pygame.transform.smoothscale(p_av, (28, 28))
      surface.blit(mini_av, (c_rect.x + (card_w - 28) // 2, c_rect.y + 6))
    short_name = prof["name"][:7]
    nx = c_rect.x + max(4, (card_w - text_width(short_name)) // 2)
    draw_label(surface, short_name, (nx, c_rect.y + 38), (240, 242, 248))
    elo_str = str(prof["elo"])
    ex = c_rect.x + max(4, (card_w - text_width(elo_str)) // 2)
    draw_label(surface, elo_str, (ex, c_rect.y + 55), prof["accent"])
    rects[f"bot_prof_{prof['id']}"] = c_rect

  y += card_h + 14
  for key, label, val in [
      ("custom", "CUSTOM BOARD", "EDIT"),
      ("close", "RESUME", "ESC"),
  ]:
    row_rect = pygame.Rect(panel.x + 22, y, panel.width - 44, 42)
    fill = (52, 64, 88) if key == game_mode else (44, 48, 59)
    border = (140, 210, 255) if key == game_mode else (78, 84, 102)
    pygame.draw.rect(surface, fill, row_rect, border_radius=8)
    pygame.draw.rect(surface, border, row_rect, width=1, border_radius=8)
    draw_label(
        surface, label, (row_rect.x + 14, row_rect.y + 14), (235, 238, 245)
    )
    val_x = row_rect.right - text_width(val) - 14
    draw_label(
        surface, val, (val_x, row_rect.y + 14), (140, 210, 255)
    )
    rects[key] = row_rect
    y += 50

  return rects


def draw_settings_modal(surface, settings, board_img_available):
  dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
  dim.fill((0, 0, 0, 165))
  surface.blit(dim, (0, 0))

  panel = pygame.Rect(80, 95, 480, 445)
  pygame.draw.rect(surface, (30, 33, 41), panel, border_radius=14)
  pygame.draw.rect(surface, (110, 116, 136), panel, width=2, border_radius=14)
  draw_label(
      surface,
      "SETTINGS",
      (panel.x + 24, panel.y + 20),
      (255, 255, 255),
      large=True,
  )

  theme_label = (
      "BROWN PNG"
      if (settings["use_brown_img"] and board_img_available)
      else "DARK GRID"
  )
  rows = [
      ("legal_moves", "MOVE HINTS", "ON" if settings["legal_moves"] else "OFF"),
      ("sound", "SOUND FX", "ON" if settings["sound"] else "OFF"),
      ("flipped", "FLIP BOARD", "ON" if settings["flipped"] else "OFF"),
      ("use_brown_img", "BOARD THEME", theme_label),
      ("reset", "RESET BOARD", "RESET"),
      ("close", "RESUME", "ESC"),
  ]

  rects = {}
  y = panel.y + 74
  for key, label, val in rows:
    row_rect = pygame.Rect(panel.x + 24, y, panel.width - 48, 44)
    pygame.draw.rect(surface, (44, 48, 59), row_rect, border_radius=8)
    pygame.draw.rect(surface, (78, 84, 102), row_rect, width=1, border_radius=8)

    draw_label(
        surface, label, (row_rect.x + 14, row_rect.y + 15), (235, 238, 245)
    )
    val_x = row_rect.right - text_width(val) - 14
    draw_label(surface, val, (val_x, row_rect.y + 15), (140, 210, 255))
    rects[key] = row_rect
    y += 56

  return rects


def reset_board(custom_board=None):
  is_custom = custom_board is not None
  src = custom_board if is_custom else START_BOARD
  copied = [row[:] for row in src]
  rights = default_castling_rights(copied if is_custom else None)
  return copied, True, None, [], None, None, rights


def finish_turn(
    board, white_turn, did_capture, sounds, sound_on, en_passant, castling_rights
):
  next_turn = not white_turn
  if not has_any_legal_move(board, next_turn, en_passant, castling_rights):
    play_sound(sounds, "check", sound_on)
  elif in_check(board, next_turn):
    play_sound(sounds, "check", sound_on)
  elif did_capture:
    play_sound(sounds, "capture", sound_on)
  else:
    play_sound(sounds, "move", sound_on)
  return next_turn, None, []


board_img = load_board_image()
piece_images = load_pieces()
bot_avatars = load_bot_avatars(32)
sounds = load_sounds()

game_mode = "standard"  # "standard", "bot", "custom"
bot_side = "black"  # "black" or "white"
bot_profile_idx = 2  # ANTONIO (1500) by default
custom_board = [row[:] for row in START_BOARD]
custom_brush = "P"
custom_editing = False

(
    board,
    white_turn,
    selected,
    legal_moves,
    en_passant,
    pending_promo,
    castling_rights,
) = reset_board()
settings = {
    "legal_moves": True,
    "sound": True,
    "flipped": False,
    "use_brown_img": board_img is not None,
}
mode_menu_open = False
settings_open = False
bot_cooldown = 0

running = True
while running:
  bot_profile = BOT_PROFILES[bot_profile_idx]
  bot_is_white = game_mode == "bot" and bot_side == "white"
  bot_is_black = game_mode == "bot" and bot_side == "black"
  is_bot_turn = (
      (not custom_editing)
      and (pending_promo is None)
      and ((white_turn and bot_is_white) or ((not white_turn) and bot_is_black))
  )

  kings_ok = both_kings_present(board)
  status_text = ""
  if pending_promo is not None:
    status_text = "PROMOTE"
  elif custom_editing:
    status_text = "EDIT"
  elif not kings_ok:
    status_text = "NO KING"
  elif not has_any_legal_move(board, white_turn, en_passant, castling_rights):
    if in_check(board, white_turn):
      status_text = "CHECKMATE"
    else:
      status_text = "STALEMATE"
  elif in_check(board, white_turn):
    status_text = "CHECK"
  elif is_bot_turn:
    status_text = "THINKING"

  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False

    elif event.type == pygame.KEYDOWN:
      if pending_promo is not None:
        key_map = {
            pygame.K_q: "Q",
            pygame.K_r: "R",
            pygame.K_b: "B",
            pygame.K_n: "N",
        }
        if event.key in key_map:
          sr, sc, nr, nc, ep_snap, cap_flag, rights_snap = pending_promo
          board, en_passant, _, _, castling_rights = apply_move(
              board,
              sr,
              sc,
              nr,
              nc,
              ep_snap,
              key_map[event.key],
              rights_snap,
          )
          pending_promo = None
          white_turn, selected, legal_moves = finish_turn(
              board,
              white_turn,
              cap_flag,
              sounds,
              settings["sound"],
              en_passant,
              castling_rights,
          )
          bot_cooldown = 18
        continue

      if event.key == pygame.K_m:
        mode_menu_open = not mode_menu_open
        if mode_menu_open:
          settings_open = False
        play_sound(sounds, "notify", settings["sound"])
      elif event.key == pygame.K_s:
        settings_open = not settings_open
        if settings_open:
          mode_menu_open = False
        play_sound(sounds, "notify", settings["sound"])
      elif event.key == pygame.K_ESCAPE:
        if settings_open:
          settings_open = False
        elif mode_menu_open:
          mode_menu_open = False

    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
      pos = event.pos

      if pending_promo is not None:
        for_w = board[pending_promo[0]][pending_promo[1]].isupper()
        p_rects = draw_promotion_modal(screen, for_w, piece_images)
        for p_key, r_box in p_rects.items():
          if r_box.collidepoint(pos):
            sr, sc, nr, nc, ep_snap, cap_flag, rights_snap = pending_promo
            board, en_passant, _, _, castling_rights = apply_move(
                board, sr, sc, nr, nc, ep_snap, p_key, rights_snap
            )
            pending_promo = None
            white_turn, selected, legal_moves = finish_turn(
                board,
                white_turn,
                cap_flag,
                sounds,
                settings["sound"],
                en_passant,
                castling_rights,
            )
            bot_cooldown = 18
            break
        continue

      if mode_menu_open:
        rects = draw_mode_modal(
            screen, game_mode, bot_side, bot_profile, bot_avatars
        )
        if rects["standard"].collidepoint(pos):
          game_mode = "standard"
          custom_editing = False
          (
              board,
              white_turn,
              selected,
              legal_moves,
              en_passant,
              pending_promo,
              castling_rights,
          ) = reset_board()
          mode_menu_open = False
          play_sound(sounds, "notify", settings["sound"])
        elif rects["bot"].collidepoint(pos):
          game_mode = "bot"
          custom_editing = False
          (
              board,
              white_turn,
              selected,
              legal_moves,
              en_passant,
              pending_promo,
              castling_rights,
          ) = reset_board()
          bot_cooldown = 18
          mode_menu_open = False
          play_sound(sounds, "notify", settings["sound"])
        elif rects["bot_side"].collidepoint(pos):
          bot_side = "white" if bot_side == "black" else "black"
          if game_mode == "bot":
            (
                board,
                white_turn,
                selected,
                legal_moves,
                en_passant,
                pending_promo,
                castling_rights,
            ) = reset_board()
            bot_cooldown = 18
          play_sound(sounds, "notify", settings["sound"])
        elif rects["custom"].collidepoint(pos):
          game_mode = "custom"
          custom_editing = True
          board = [row[:] for row in custom_board]
          selected = None
          legal_moves = []
          en_passant = None
          pending_promo = None
          castling_rights = default_castling_rights(board)
          mode_menu_open = False
          play_sound(sounds, "notify", settings["sound"])
        elif rects["close"].collidepoint(pos):
          mode_menu_open = False
        else:
          for idx, prof in enumerate(BOT_PROFILES):
            k = f"bot_prof_{prof['id']}"
            if k in rects and rects[k].collidepoint(pos):
              bot_profile_idx = idx
              game_mode = "bot"
              custom_editing = False
              (
                  board,
                  white_turn,
                  selected,
                  legal_moves,
                  en_passant,
                  pending_promo,
                  castling_rights,
              ) = reset_board()
              bot_cooldown = 18
              mode_menu_open = False
              play_sound(sounds, "notify", settings["sound"])
              break
        continue

      if settings_open:
        rects = draw_settings_modal(screen, settings, board_img is not None)
        if rects["legal_moves"].collidepoint(pos):
          settings["legal_moves"] = not settings["legal_moves"]
          play_sound(sounds, "notify", settings["sound"])
        elif rects["sound"].collidepoint(pos):
          settings["sound"] = not settings["sound"]
          play_sound(sounds, "notify", settings["sound"])
        elif rects["flipped"].collidepoint(pos):
          settings["flipped"] = not settings["flipped"]
          play_sound(sounds, "notify", settings["sound"])
        elif rects["use_brown_img"].collidepoint(pos):
          if board_img is not None:
            settings["use_brown_img"] = not settings["use_brown_img"]
            play_sound(sounds, "notify", settings["sound"])
        elif rects["reset"].collidepoint(pos):
          if custom_editing:
            custom_board = [row[:] for row in START_BOARD]
            board = [row[:] for row in custom_board]
            castling_rights = default_castling_rights()
          else:
            src = custom_board if game_mode == "custom" else START_BOARD
            (
                board,
                white_turn,
                selected,
                legal_moves,
                en_passant,
                pending_promo,
                castling_rights,
            ) = reset_board(src if game_mode == "custom" else None)
            bot_cooldown = 18
          settings_open = False
          play_sound(sounds, "notify", settings["sound"])
        elif rects["close"].collidepoint(pos):
          settings_open = False
        continue

      if custom_editing:
        ed_rects = draw_custom_editor_ui(
            screen,
            custom_brush,
            piece_images,
            bot_avatars.get(bot_profile["id"]),
            game_mode == "bot",
        )
        handled_bar = False
        for key, r_box in ed_rects.items():
          if r_box.collidepoint(pos):
            if key.startswith("brush_"):
              custom_brush = key.split("_", 1)[1]
              play_sound(sounds, "notify", settings["sound"])
            elif key == "clear_custom":
              custom_board = [["." for _ in range(COLS)] for _ in range(ROWS)]
              board = [row[:] for row in custom_board]
              castling_rights = default_castling_rights(board)
              play_sound(sounds, "notify", settings["sound"])
            elif key == "start_custom":
              custom_board = [row[:] for row in board]
              custom_editing = False
              white_turn = True
              selected = None
              legal_moves = []
              en_passant = None
              pending_promo = None
              castling_rights = default_castling_rights(board)
              bot_cooldown = 18
              play_sound(sounds, "notify", settings["sound"])
            handled_bar = True
            break
        if handled_bar:
          continue

        clicked = screen_to_board(pos, settings["flipped"])
        if clicked is not None:
          cr, cc = clicked
          board[cr][cc] = custom_brush
          custom_board[cr][cc] = custom_brush
          castling_rights = default_castling_rights(board)
          play_sound(sounds, "move", settings["sound"])
        continue

      mode_tag = {"standard": "2P", "bot": "BOT", "custom": "CUST"}[game_mode]
      turn_label = "WHITE" if white_turn else "BLACK"
      top_info = f"{mode_tag} | {turn_label}" + (
          f" | {status_text}" if status_text else ""
      )
      _, _, modes_btn, settings_btn = get_top_bar_rects(
          top_info, game_mode == "bot"
      )
      if modes_btn.collidepoint(pos):
        mode_menu_open = True
        play_sound(sounds, "notify", settings["sound"])
        continue
      if settings_btn.collidepoint(pos):
        settings_open = True
        play_sound(sounds, "notify", settings["sound"])
        continue

      if is_bot_turn or not kings_ok:
        continue

      if status_text in ("CHECKMATE", "STALEMATE"):
        continue

      clicked = screen_to_board(pos, settings["flipped"])
      if clicked is None:
        continue

      r, c = clicked
      if selected is not None and (r, c) in legal_moves:
        sr, sc = selected
        moving = board[sr][sc]
        is_promo_move = (moving == "P" and r == 0) or (moving == "p" and r == 7)
        was_ep = is_en_passant_move(board, sr, sc, r, c, en_passant)
        did_cap = (board[r][c] != ".") or was_ep

        if is_promo_move:
          pending_promo = (sr, sc, r, c, en_passant, did_cap, castling_rights)
          selected = None
          legal_moves = []
        else:
          board, en_passant, _, _, castling_rights = apply_move(
              board, sr, sc, r, c, en_passant, "Q", castling_rights
          )
          white_turn, selected, legal_moves = finish_turn(
              board,
              white_turn,
              did_cap,
              sounds,
              settings["sound"],
              en_passant,
              castling_rights,
          )
          bot_cooldown = 18
      else:
        piece = board[r][c]
        if piece != "." and is_white(piece) == white_turn:
          selected = (r, c)
          legal_moves = get_legal_moves(
              board, r, c, en_passant, castling_rights
          )
        else:
          selected = None
          legal_moves = []

  if (
      (not mode_menu_open)
      and (not settings_open)
      and (pending_promo is None)
      and kings_ok
      and is_bot_turn
      and status_text not in ("CHECKMATE", "STALEMATE")
  ):
    if bot_cooldown > 0:
      bot_cooldown -= 1
    else:
      move = choose_bot_move(
          board, white_turn, en_passant, castling_rights, bot_profile
      )
      if move is not None:
        (sr, sc), (nr, nc) = move
        board, en_passant, did_cap, _, castling_rights = apply_move(
            board, sr, sc, nr, nc, en_passant, "Q", castling_rights
        )
        white_turn, _, _ = finish_turn(
            board,
            white_turn,
            did_cap,
            sounds,
            settings["sound"],
            en_passant,
            castling_rights,
        )

  draw_board(screen, board_img, settings["use_brown_img"], settings["flipped"])
  if not custom_editing:
    draw_highlights(
        screen, selected, legal_moves, settings["legal_moves"], settings["flipped"]
    )
  draw_pieces(screen, board, piece_images, settings["flipped"])

  if custom_editing:
    draw_custom_editor_ui(
        screen,
        custom_brush,
        piece_images,
        bot_avatars.get(bot_profile["id"]),
        game_mode == "bot",
    )
  else:
    draw_top_bar(
        screen,
        game_mode,
        bot_side,
        white_turn,
        status_text,
        bot_profile,
        bot_avatars,
    )

  if pending_promo is not None:
    draw_promotion_modal(
        screen,
        board[pending_promo[0]][pending_promo[1]].isupper(),
        piece_images,
    )
  elif mode_menu_open:
    draw_mode_modal(
        screen, game_mode, bot_side, bot_profile, bot_avatars
    )
  elif settings_open:
    draw_settings_modal(screen, settings, board_img is not None)

  pygame.display.flip()
  clock.tick(60)

pygame.quit()
sys.exit()