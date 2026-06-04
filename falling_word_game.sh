#!/bin/bash

words=("linux" "bash" "devops" "server" "network" "code" "terminal" "script" "project" "ubuntu" "mention" "informatique" "mathematique" "technologie" "statistique" "appliquer" "ordinateur")
active_words=()
active_timers=()

score=0
miss=0
max_miss=5
max_words=3
word_lifetime=5
target_score=150

GREEN="\033[0;32m"
RED="\033[0;31m"
YELLOW="\033[1;33m"
CYAN="\033[0;36m"
NC="\033[0m"

MOVE_TOP="\033[H"        # curseur en haut à gauche
CLEAR_LINE="\033[2K"     # effacer la ligne courante

cleanup() { echo ""; exit 0; }
trap cleanup SIGINT SIGTERM

# =========================
# MENU
# =========================
menu() {
    clear
    echo -e "${CYAN}╔════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║           FALLING WORD GAME            ║${NC}"
    echo -e "${CYAN}╚════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${YELLOW}Choisissez votre difficulté :${NC}"
    echo ""
    echo -e "  ${GREEN}1) Facile${NC}    - 3 mots, 7 sec, 7 vies"
    echo -e "  ${YELLOW}2) Normal${NC}    - 4 mots, 5 sec, 5 vies"
    echo -e "  ${RED}3) Difficile${NC} - 5 mots, 3 sec, 4 vies"
    echo ""
    read -r -p "👉 Ton choix : " level

    case $level in
        1) max_words=3; word_lifetime=7; max_miss=7; target_score=100
           echo -e "\n${GREEN}Mode Facile !${NC}" ;;
        2) max_words=4; word_lifetime=5; max_miss=5; target_score=150
           echo -e "\n${YELLOW}Mode Normal !${NC}" ;;
        3) max_words=5; word_lifetime=3; max_miss=4; target_score=200
           echo -e "\n${RED}Mode Difficile !${NC}" ;;
        *) max_words=4; word_lifetime=5; max_miss=5; target_score=150
           echo -e "\n${YELLOW}Mode Normal par défaut${NC}" ;;
    esac
    sleep 1
}


# BARRE DE PROGRESSION

draw_progress_bar() {
    local remaining=$1 total=$2 width=20
    local filled=$((remaining * width / total))
    echo -n "["
    for ((i=0; i<width; i++)); do
        [ $i -lt $filled ] && echo -n "█" || echo -n "░"
    done
    echo -n "] ${remaining}s"
}

# AFFICHAGE
# Nombre fixe de lignes dans la zone de jeu (hors ligne de saisie)
DISPLAY_LINES=0

draw() {
    # Revenir en haut SANS effacer l'écran entier
    echo -ne "${MOVE_TOP}"

    echo -e "${CLEAR_LINE}${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CLEAR_LINE}${CYAN}║                    FALLING WORD GAME                      ║${NC}"
    echo -e "${CLEAR_LINE}${CYAN}╠══════════════════════════════════════════════════════════╣${NC}"
    printf "${CLEAR_LINE}${CYAN}║${NC}  Score: ${GREEN}%-4d${NC}                  Miss: ${RED}%d${NC}/${YELLOW}%-3d${NC}                  ${CYAN}║${NC}\n" $score $miss $max_miss
    echo -e "${CLEAR_LINE}${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
    echo -e "${CLEAR_LINE}"

    if [ ${#active_words[@]} -eq 0 ]; then
        echo -e "${CLEAR_LINE}  ${YELLOW}✨ Aucun mot actif...${NC}"
    else
        echo -e "${CLEAR_LINE}  ${CYAN}📝 MOTS ACTIFS :${NC}"
        echo -e "${CLEAR_LINE}"
        for i in "${!active_words[@]}"; do
            printf "${CLEAR_LINE}  ${GREEN}%-15s${NC} " "${active_words[$i]}"
            draw_progress_bar ${active_timers[$i]} $word_lifetime
            echo ""
        done
    fi

    # Lignes vides pour remplir jusqu'à max_words (évite les décalages)
    local shown=${#active_words[@]}
    for ((i=shown; i<max_words; i++)); do
        echo -e "${CLEAR_LINE}"
    done

    echo -e "${CLEAR_LINE}"
    echo -e "${CLEAR_LINE}${CYAN}══════════════════════════════════════════════════════════${NC}"
    # La ligne de saisie — on NE l'efface PAS pour ne pas perdre ce que l'utilisateur tape
    echo -ne "${CLEAR_LINE}${YELLOW}👉 Votre mot : ${NC}"
}


# GESTION DES MOTS
add_word() {
    [ ${#active_words[@]} -lt $max_words ] || return
    local idx=$((RANDOM % ${#words[@]}))
    active_words+=("${words[$idx]}")
    active_timers+=($word_lifetime)
}

remove_word() {
    unset "active_words[$1]" "active_timers[$1]"
    active_words=("${active_words[@]}")
    active_timers=("${active_timers[@]}")
}

check_input() {
    for i in "${!active_words[@]}"; do
        if [ "$1" == "${active_words[$i]}" ]; then
            score=$((score + 10))
            remove_word $i
            return 0
        fi
    done
    miss=$((miss + 1))
    return 1
}

update_timers() {
    local i=0
    while [ $i -lt ${#active_timers[@]} ]; do
        active_timers[$i]=$((active_timers[$i] - 1))
        if [ ${active_timers[$i]} -le 0 ]; then
            remove_word $i
            miss=$((miss + 1))
        else
            i=$((i + 1))
        fi
    done
}


# FIN DE PARTIE
show_end_game() {
    clear
    if [ $score -ge $target_score ]; then
        echo -e "${GREEN}"
        echo "╔════════════════════════════════════════╗"
        echo "║          FÉLICITATIONS !               ║"
        echo "║      VOUS AVEZ GAGNÉ LA PARTIE !       ║"
        printf "║      Score final : %-6d points       ║\n" $score
        echo "╚════════════════════════════════════════╝"
        echo -e "${NC}"
    else
        echo -e "${RED}"
        echo "╔════════════════════════════════════════╗"
        echo "║            GAME OVER !                 ║"
        echo "║      VOUS AVEZ PERDU LA PARTIE         ║"
        printf "║      Score final : %-6d points       ║\n" $score
        echo "╚════════════════════════════════════════╝"
        echo -e "${NC}"
    fi
}


# BOUCLE PRINCIPALE
main() {
    menu
    for i in $(seq 1 $max_words); do add_word; done

    clear
    echo -e "${YELLOW}Prépare-toi...${NC}"
    for i in 3 2 1; do echo -n "$i... "; sleep 1; done
    echo -e "\n${GREEN}C'EST PARTI !${NC}\n"
    sleep 1

    # Effacement initial complet une seule fois
    clear

    local last_update=$(date +%s)
    local input=""

    while true; do
        local current_time=$(date +%s)
        if [ $((current_time - last_update)) -ge 1 ]; then
            update_timers
            last_update=$current_time
            [ ${#active_words[@]} -lt $max_words ] && [ $((RANDOM % 3)) -eq 0 ] && add_word
        fi

        # Redessine SANS effacer l'écran
        draw

        # Lecture avec timeout 1s — le curseur reste sur la ligne de saisie
        read -r -t 1 input

        [ "$input" == "quit" ] && break

        if [ -n "$input" ]; then
            check_input "$input"
            input=""
        fi

        [ $score -ge $target_score ] || [ $miss -ge $max_miss ] && { show_end_game; break; }
    done

    echo -e "\n${CYAN}Merci d'avoir joué !${NC}\n"
}

main
