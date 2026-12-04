import flet as ft

from players import (
    add_player,
    get_players,
    count_inside,
    check_in,
    check_out,
    delete_player
)

from database import (
    get_history,
    delete_all_history,
    create_match,
    update_match_score,
    get_active_matches
)


def main(page: ft.Page):

    # =====================================
    # PAGE SETTINGS
    # =====================================

    page.title = "Pickleball Playground System"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#F1F5F9"
    page.padding = 0
    page.scroll = None

    selected_page = "Dashboard"

    NAVY = "#002B5B"
    DARK_BLUE = "#003B80"
    BLUE = "#0875E8"
    LIGHT_BLUE = "#E2F0FF"
    WHITE = "#FFFFFF"
    TEXT = "#10264A"
    MUTED = "#64748B"
    GREEN = "#16A34A"
    RED = "#DC2626"

    # =====================================
    # INPUT FIELDS
    # =====================================

    player_name = ft.TextField(
        label="Player Name",
        hint_text="Enter player name",
        width=350,
        bgcolor=WHITE,
        border_color="#CBD5E1",
    )

    search_player = ft.TextField(
        label="Search Player",
        hint_text="Enter player name to search",
        prefix_icon=ft.Icons.SEARCH,
        width=350,
        bgcolor=WHITE,
        border_color="#CBD5E1",
    )

    capacity = ft.TextField(
        label="Maximum Capacity",
        value="20",
        width=200,
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=WHITE,
    )

    # =====================================
    # DASHBOARD COUNTERS
    # =====================================

    inside_text = ft.Text(
        "0",
        size=30,
        weight=ft.FontWeight.BOLD,
        color="#15803D"
    )

    available_text = ft.Text(
        "20",
        size=30,
        weight=ft.FontWeight.BOLD,
        color=BLUE
    )

    total_text = ft.Text(
        "0",
        size=30,
        weight=ft.FontWeight.BOLD,
        color="#7E22CE"
    )

    message = ft.Text(size=14)

    players_list = ft.Column(spacing=10)
    history_list = ft.Column(spacing=10)
    court_list = ft.Column(spacing=15)

    # =====================================
    # REFRESH PLAYERS
    # =====================================

    def refresh_players():

        players = get_players()
        inside = count_inside()

        try:
            max_capacity = int(capacity.value)
        except (ValueError, TypeError):
            max_capacity = 20

        inside_text.value = str(inside)

        available_text.value = str(
            max(0, max_capacity - inside)
        )

        total_text.value = str(len(players))

        players_list.controls.clear()

        search_text = search_player.value.strip().lower()

        filtered_players = [
            player for player in players
            if search_text in player[1].lower()
        ]

        if not filtered_players:

            players_list.controls.append(
                ft.Text(
                    "No player found.",
                    color=RED
                )
            )

        for player in filtered_players:

            player_id = player[0]
            name = player[1]
            status = player[2]

            status_color = (
                GREEN if status == "IN" else RED
            )

            player_card = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            name,
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color=TEXT,
                        ),

                        ft.Text(
                            "STATUS: " + status,
                            color=status_color,
                            weight=ft.FontWeight.BOLD,
                        ),

                        ft.Row(
                            controls=[
                                ft.Button(
                                    content="CHECK IN",
                                    disabled=(status == "IN"),
                                    on_click=lambda e, pid=player_id:
                                        player_check_in(pid),
                                    bgcolor=BLUE,
                                    color=WHITE,
                                ),

                                ft.Button(
                                    content="CHECK OUT",
                                    disabled=(status == "OUT"),
                                    on_click=lambda e, pid=player_id:
                                        player_check_out(pid),
                                ),

                                ft.Button(
                                    content="DELETE",
                                    icon=ft.Icons.DELETE,
                                    on_click=lambda e, pid=player_id:
                                        remove_player(pid),
                                    bgcolor="#FEE2E2",
                                    color=RED,
                                ),
                            ],
                            wrap=True,
                        ),
                    ],
                    spacing=10,
                ),
                bgcolor=WHITE,
                padding=20,
                border_radius=12,
                border=ft.Border.all(1, "#DBEAFE"),
                width=450,
            )

            players_list.controls.append(player_card)

        page.update()

    # =====================================
    # REFRESH HISTORY
    # =====================================

    def refresh_history():

        records = get_history()

        history_list.controls.clear()

        if not records:

            history_list.controls.append(
                ft.Text(
                    "No player activity recorded yet.",
                    color=MUTED
                )
            )

        for record in records:

            name = record[0]
            activity = record[1]
            date_time = record[2]

            activity_color = (
                GREEN if activity == "CHECK IN" else RED
            )

            history_card = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            name,
                            weight=ft.FontWeight.BOLD,
                            size=16,
                            color=TEXT
                        ),

                        ft.Text(
                            activity,
                            color=activity_color,
                            weight=ft.FontWeight.BOLD
                        ),

                        ft.Text(
                            date_time,
                            color=MUTED,
                            size=12
                        ),
                    ],
                    spacing=5,
                ),
                bgcolor=WHITE,
                padding=15,
                border_radius=10,
                border=ft.Border.all(1, "#DBEAFE"),
            )

            history_list.controls.append(history_card)

        page.update()

    # =====================================
    # REFRESH COURTS
    # =====================================

    def refresh_courts():

        court_list.controls.clear()

        players = get_players()

        available_players = [
            player for player in players
            if player[2] == "IN"
        ]

        active_matches = get_active_matches()

        for court_number in range(1, 3):

            match = next(
                (
                    item for item in active_matches
                    if item[1] == court_number
                ),
                None
            )

            # PLAYER DROPDOWNS

            player1_dropdown = ft.Dropdown(
                label="Player 1",
                width=210,
                options=[
                    ft.dropdown.Option(
                        key=str(p[0]),
                        text=p[1]
                    )
                    for p in available_players
                ],
            )

            player2_dropdown = ft.Dropdown(
                label="Player 2",
                width=210,
                options=[
                    ft.dropdown.Option(
                        key=str(p[0]),
                        text=p[1]
                    )
                    for p in available_players
                ],
            )

            # START MATCH

            def start_game(
                e,
                court=court_number,
                p1=player1_dropdown,
                p2=player2_dropdown
            ):

                if not p1.value or not p2.value:

                    message.value = "Please select two players!"
                    message.color = RED
                    page.update()
                    return

                if p1.value == p2.value:

                    message.value = "Select two different players!"
                    message.color = RED
                    page.update()
                    return

                result = create_match(
                    court,
                    int(p1.value),
                    int(p2.value)
                )

                if result:

                    message.value = (
                        f"Match successfully started on Court {court}!"
                    )
                    message.color = GREEN

                else:

                     message.value = (
                        "Unable to start match. Check player status, "
                        "active matches, or court availability."
                    )
                     message.color = RED

                refresh_courts()
                page.update()

            # AVAILABLE COURT

            if match is None:

                court_card = ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(
                                        f"COURT {court_number}",
                                        size=20,
                                        weight=ft.FontWeight.BOLD,
                                        color=TEXT,
                                    ),

                                    ft.Text(
                                        "🟢 AVAILABLE",
                                        color=GREEN,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            ),

                            ft.Row(
                                controls=[
                                    player1_dropdown,
                                    player2_dropdown,
                                ],
                                wrap=True,
                            ),

                            ft.Button(
                                content="START MATCH",
                                icon=ft.Icons.PLAY_ARROW,
                                on_click=start_game,
                                bgcolor=BLUE,
                                color=WHITE,
                            ),
                        ],
                        spacing=12,
                    ),
                    bgcolor="#FFF9EF",
                    padding=20,
                    border_radius=12,
                    border=ft.Border.all(1, "#E5E7EB"),
                    width=250,
                )

            # ACTIVE COURT

            else:

                match_id = match[0]
                player1_name = match[3]
                player2_name = match[5]
                score1 = match[6]
                score2 = match[7]

                score1_input = ft.TextField(
                    label=player1_name,
                    value=str(score1),
                    width=130,
                    keyboard_type=ft.KeyboardType.NUMBER,
                    text_align=ft.TextAlign.CENTER,
                )

                score2_input = ft.TextField(
                    label=player2_name,
                    value=str(score2),
                    width=130,
                    keyboard_type=ft.KeyboardType.NUMBER,
                    text_align=ft.TextAlign.CENTER,
                )

                # SAVE SCORE

                def save_score(
                    e,
                    mid=match_id,
                    s1=score1_input,
                    s2=score2_input,
                    n1=player1_name,
                    n2=player2_name,
                ):

                    try:

                        first_score = int(s1.value)
                        second_score = int(s2.value)

                        if first_score < 0 or second_score < 0:
                            raise ValueError

                    except (ValueError, TypeError):

                        message.value = "Please enter valid scores!"
                        message.color = RED
                        page.update()
                        return

                    if update_match_score(
                        mid,
                        first_score,
                        second_score
                    ):

                        if (
                            first_score >= 11
                            and first_score - second_score >= 2
                        ):

                            message.value = n1 + " WINS THE MATCH!"

                        elif (
                            second_score >= 11
                            and second_score - first_score >= 2
                        ):

                            message.value = n2 + " WINS THE MATCH!"

                        else:

                            message.value = "Score successfully updated!"

                        message.color = GREEN

                    else:

                        message.value = "Unable to update score!"
                        message.color = RED

                    refresh_courts()
                    page.update()

                # ACTIVE COURT CARD

                court_card = ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                f"COURT {court_number}",
                                size=20,
                                weight=ft.FontWeight.BOLD,
                                color=TEXT,
                            ),

                            ft.Text(
                                "🟡 MATCH IN PROGRESS",
                                color="#D97706",
                                weight=ft.FontWeight.BOLD,
                            ),

                            ft.Row(
                                controls=[
                                    score1_input,

                                    ft.Text(
                                        "VS",
                                        weight=ft.FontWeight.BOLD,
                                    ),

                                    score2_input,
                                ],
                                wrap=True,
                                alignment=ft.MainAxisAlignment.CENTER,
                            ),

                            ft.Button(
                                content="UPDATE SCORE",
                                icon=ft.Icons.SAVE,
                                on_click=save_score,
                                bgcolor=BLUE,
                                color=WHITE,
                            ),
                        ],
                        spacing=12,
                    ),
                    bgcolor=LIGHT_BLUE,
                    padding=20,
                    border_radius=12,
                    border=ft.Border.all(1, "#A9D1FF"),
                    width=250,
                )

            court_list.controls.append(court_card)

        page.update()

    # =====================================
    # ADD PLAYER
    # =====================================

    def add_new_player(e):

        name = player_name.value.strip()

        if not name:

            message.value = "Please enter player name!"
            message.color = RED
            page.update()
            return

        add_player(name)

        player_name.value = ""

        message.value = name + " successfully added!"
        message.color = GREEN

        refresh_players()
        refresh_courts()
        page.update()

    # =====================================
    # PLAYER CHECK IN
    # =====================================

    def player_check_in(player_id):

        try:

            max_capacity = int(capacity.value)

            if max_capacity <= 0:
                raise ValueError

        except (ValueError, TypeError):

            message.value = "Invalid playground capacity!"
            message.color = RED
            page.update()
            return

        if check_in(player_id, max_capacity):

            message.value = "Player successfully checked in!"
            message.color = GREEN

        else:

            message.value = (
                "Playground is full or player is already IN!"
            )
            message.color = RED

        refresh_players()
        refresh_history()
        refresh_courts()
        page.update()

    # =====================================
    # PLAYER CHECK OUT
    # =====================================

    def player_check_out(player_id):

        if check_out(player_id):

            message.value = "Player successfully checked out!"
            message.color = GREEN

        else:

            message.value = "Player is already OUT!"
            message.color = RED

        refresh_players()
        refresh_history()
        refresh_courts()
        page.update()

    # =====================================
    # DELETE PLAYER
    # =====================================

    def remove_player(player_id):

        delete_player(player_id)

        message.value = "Player successfully deleted!"
        message.color = GREEN

        refresh_players()
        refresh_history()
        refresh_courts()
        page.update()

    # =====================================
    # UPDATE CAPACITY
    # =====================================

    def update_capacity(e):

        try:

            new_capacity = int(capacity.value)

            if new_capacity <= 0:
                raise ValueError

        except (ValueError, TypeError):

            message.value = "Please enter a valid capacity!"
            message.color = RED
            page.update()
            return

        if new_capacity < count_inside():

            message.value = (
                "Capacity cannot be lower than current players inside!"
            )
            message.color = RED
            page.update()
            return

        message.value = "Capacity successfully updated!"
        message.color = GREEN

        refresh_players()
        page.update()

    # =====================================
    # DELETE ALL HISTORY
    # =====================================

    def clear_history(e):

        delete_all_history()

        message.value = "All player history deleted!"
        message.color = GREEN

        refresh_history()
        page.update()

    # =====================================
    # HEADER
    # =====================================

    header = ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(
                    "🏓  PICKLEBALL PLAYGROUND",
                    size=25,
                    weight=ft.FontWeight.BOLD,
                    color=WHITE,
                    width=float("inf")
                ),
                ft.Text(
                    "Player Management System",
                    size=15,
                    color="#DCEBFF",
                    
                    
                    
                ),
            ],
            spacing=3,
        ),
        bgcolor=DARK_BLUE,
        padding=16,
        border_radius=12,
    )

    # =====================================
    # DASHBOARD PAGE
    # =====================================

    dashboard_content = ft.Column(
        controls=[
            ft.Container(
                content=ft.Text(
                    "📊  PLAYGROUND OVERVIEW",
                    size=17,
                    weight=ft.FontWeight.BOLD,
                    color=WHITE,
                ),
                bgcolor="#0056B8",
                padding=16,
                border_radius=8,
                width=float("inf"),
            ),

            ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Column([
                            ft.Text(
                                "PLAYERS INSIDE",
                                size=12,
                                color=TEXT,
                               
                            ),
                            inside_text,
                        ]),
                        bgcolor="#E1FAEE",
                        padding=20,
                        border_radius=12,
                        width=200,
                        height=95,
                        border=ft.Border.all(1, "#B7E9CD"),
                        
                    ),
                     
                    ft.Container(
                        content=ft.Column([
                            ft.Text(
                                "AVAILABLE SLOTS",
                                size=13,
                                color=TEXT,
                            ),
                            available_text,
                        ]),
                        bgcolor=LIGHT_BLUE,
                        padding=20,
                        border_radius=12,
                        width=190,
                        height=95,
                        border=ft.Border.all(1, "#B9D9FF"),
                    ),

                    ft.Container(
                        content=ft.Column([
                            ft.Text(
                                "TOTAL PLAYERS",
                                size=13,
                                color=TEXT,
                            ),
                            total_text,
                        ]),
                        bgcolor="#F1E5FF",
                        padding=20,
                        border_radius=12,
                        width=250,
                        height=95,
                        border=ft.Border.all(1, "#DDC5FF"),
                    ),
                ],
                spacing=15,
                wrap=True,
            ),

            ft.Divider(),

            ft.Container(
                content=ft.Text(
                    "⚡  PLAYGROUND CAPACITY",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                    color=WHITE,
                ),
                bgcolor=DARK_BLUE,
                padding=12,
                border_radius=8,
                width=float("inf"),
            ),

            ft.Row(
                controls=[
                    capacity,

                    
                ],
                wrap=True,
            ),

            message,
        ],
        spacing=15,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    # =====================================
    # PLAYERS PAGE
    # =====================================

    players_content = ft.Column(
    controls=[
        # PLAYER MANAGEMENT HEADER
        ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "👥 PLAYER MANAGEMENT",
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        color=WHITE,
                    ),
                    ft.Text(
                        "Add, search, check in, check out, and manage players.",
                        size=13,
                        color="#DCEBFF",
                    ),
                ],
                spacing=8,
            ),
            bgcolor="#1066B6",
            padding=20,
            border_radius=12,
            width=float("inf"),
        ),

        ft.Divider(),

        ft.Text(
            "ADD NEW PLAYER",
            size=18,
            weight=ft.FontWeight.BOLD,
            color=TEXT,
        ),

        ft.Container(
            content=ft.Column(
                controls=[
                    player_name,

                    ft.Button(
                        content="ADD PLAYER",
                        icon=ft.Icons.PERSON_ADD,
                        on_click=add_new_player,
                        bgcolor=BLUE,
                        color=WHITE,
                        
                    ),
                ],
                spacing=15,
            ),
            bgcolor=BLUE,
            padding=20,
            border_radius=12,
            width=float("inf"),
            border=ft.Border.all(1, "#0C52A1"),
            
            
        ),

        message,

        ft.Divider(),

        ft.Text(
            "PLAYER RECORDS",
            size=20,
            weight=ft.FontWeight.BOLD,
            color=TEXT,
        ),

        search_player,

        players_list,
    ],
    spacing=15,
    scroll=ft.ScrollMode.AUTO,
    expand=True,
)
    
    # =====================================
    # HISTORY PAGE
    # =====================================

    history_content = ft.Column(
        controls=[
            ft.Text(
                "🕘 PLAYER HISTORY",
                size=22,
                weight=ft.FontWeight.BOLD,
                color=TEXT,
            ),

            ft.Text(
                "View player check-in and check-out activity.",
                size=13,
                color=MUTED,
            ),

            ft.Divider(),

            ft.Button(
                content="DELETE ALL HISTORY",
                icon=ft.Icons.DELETE,
                on_click=clear_history,
                bgcolor="#FEE2E2",
                color=RED,
            ),

            history_list,
            message,
        ],
        spacing=15,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    # =====================================
    # COURT MANAGEMENT PAGE
    # =====================================

    court_section = ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(
                    "🏓  COURT MANAGEMENT",
                    size=19,
                    weight=ft.FontWeight.BOLD,
                    color=TEXT
                ),

                ft.Text(
                    "Manage matches and player scores",
                    size=12,
                    color=MUTED
                ),

                ft.Row(
                    controls=[
                        # COURTS

                        ft.Container(
                            content=court_list,
                            width=245,
                            padding=8,
                            bgcolor="#FFF9EF",
                            border_radius=12,
                            border=ft.Border.all(1, "#E5E7EB"),
                        ),

                        # CENTER COURT VISUAL

                        ft.Container(
                            content=ft.Column(
                                controls=[
                                    ft.Text(
                                        "COURT",
                                        size=13,
                                        color=WHITE,
                                        weight=ft.FontWeight.BOLD
                                    ),

                                    ft.Container(
                                        height=2,
                                        bgcolor=WHITE,
                                        width=160
                                    ),

                                    ft.Container(
                                        height=65,
                                        bgcolor="#8B8B91",
                                        border=ft.Border.all(
                                            1, "#C9C9CE"
                                        ),
                                        border_radius=5
                                    ),

                                    ft.Row(
                                        controls=[
                                            ft.Container(
                                                width=3,
                                                height=100,
                                                bgcolor=WHITE
                                            ),
                                            ft.Container(
                                                width=3,
                                                height=100,
                                                bgcolor=WHITE
                                            )
                                        ],
                                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                                    ),

                                    ft.Container(
                                        height=2,
                                        bgcolor=WHITE,
                                        width=160
                                    ),
                                ],
                                spacing=8,
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER
                            ),
                            width=220,
                            height=220,
                            bgcolor="#85858C",
                            padding=14,
                            border_radius=8,
                        ),

                        # MOTIVATION QUOTE

                        ft.Container(
                            content=ft.Column(
                                controls=[
                                    ft.Text(
                                        "🏆  MOTIVATION QUOTE",
                                        size=15,
                                        weight=ft.FontWeight.BOLD,
                                        color="#0645A5"
                                    ),

                                    ft.Text(
                                        "❝",
                                        size=36,
                                        color=BLUE
                                    ),

                                    ft.Text(
                                        "Great players are not made "
                                        "by winning alone, but by "
                                        "dedication, discipline, "
                                        "and passion.",
                                        size=15,
                                        weight=ft.FontWeight.BOLD,
                                        italic=True,
                                        color=TEXT,
                                    ),

                                    ft.Divider(color="#A9D1FF"),
                                ],
                                spacing=6,
                            ),
                            width=250,
                            bgcolor=LIGHT_BLUE,
                            padding=15,
                            border_radius=10,
                            border=ft.Border.all(1, "#A9D1FF"),
                        ),
                    ],
                    spacing=10,
                    wrap=True,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
            ],
            spacing=8,
            scroll=ft.ScrollMode.AUTO,
        ),
        bgcolor=WHITE,
        padding=12,
        border_radius=12,
        border=ft.Border.all(1, "#DBE7F5"),
    )

    courts_content = ft.Column(
        controls=[
            court_section,
            message,
        ],
        spacing=15,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
        # SETTINGS INPUT

    settings_capacity = ft.TextField(
        label="Maximum Players",
        value="20",
        width=250,
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=WHITE,
    )

    def save_settings_capacity(e):
        capacity.value = settings_capacity.value
        update_capacity(e)
    # =====================================
    # SETTINGS PAGE
    # =====================================

    settings_content = ft.Column(
        controls=[
            ft.Text(
                "⚙️ SETTINGS",
                size=22,
                weight=ft.FontWeight.BOLD,
                color=TEXT,
            ),

            ft.Text(
                "Pickleball Playground System settings",
                size=13,
                color=MUTED,
            ),

            ft.Divider(),

            # PLAYGROUND CAPACITY
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "👥 PLAYGROUND CAPACITY",
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=TEXT,
                        ),

                        ft.Text(
                            "Set the maximum number of players.",
                            color=MUTED,
                        ),

                        settings_capacity,

                        ft.Button(
                            content="SAVE CAPACITY",
                            icon=ft.Icons.SAVE,
                            on_click=save_settings_capacity,
                            bgcolor=BLUE,
                            color=WHITE,
                        ),
                    ],
                    spacing=12,
                ),
                bgcolor=WHITE,
                padding=20,
                border_radius=12,
                border=ft.Border.all(1, "#DBE7F5"),
            ),

            # ABOUT SYSTEM
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "ℹ️ ABOUT SYSTEM",
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=TEXT,
                        ),

                        ft.Text(
                            "System: Pickleball Playground System",
                            color=TEXT,
                        ),

                        ft.Text(
                            "Version: 1.0",
                            color=TEXT,
                        ),

                        ft.Text(
                            "Purpose: Player management and court monitoring",
                            color=TEXT,
                        ),
                    ],
                    spacing=10,
                ),
                bgcolor=WHITE,
                padding=20,
                border_radius=12,
                border=ft.Border.all(1, "#DBE7F5"),
            ),

            message,
        ],
        spacing=15,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
    # =====================================
    # PAGE CONTENT SWITCHER
    # =====================================

    page_views = {
        "Dashboard": dashboard_content,
        "Players": players_content,
        "Courts": courts_content,
        "History": history_content,
        "Settings":settings_content,
    }

    main_content = ft.Container(
        content=dashboard_content,
        bgcolor="#F1F5F9",
        padding=15,
        expand=True,
    )

    # =====================================
    # SIDEBAR MENU NAVIGATION
    # =====================================

    menu_items = {}

    def update_menu_styles():

     for name, item in menu_items.items():

        is_selected = (name == selected_page)

        item.bgcolor = (
            "#1680F8" if is_selected else None
        )

        item.content.controls[0].color = (
            WHITE if is_selected else "#CBD5E1"
        )

        item.content.controls[1].color = (
            WHITE if is_selected else "#CBD5E1"
        )

    def navigate_page(page_name):

        nonlocal selected_page

        selected_page = page_name

        main_content.content = page_views[page_name]

        update_menu_styles()

        page.update()

    def create_menu_item(icon, name):

        menu_item = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text(
                        icon,
                        size=18,
                        color="#CBD5E1",
                    ),

                    ft.Text(
                        name,
                        size=14,
                        color="#CBD5E1",
                    ),
                ],
                spacing=10,
            ),
            padding=12,
            border_radius=10,
            bgcolor=None,
            on_click=lambda e, n=name: navigate_page(n),
        )

        menu_items[name] = menu_item

        return menu_item

    # =====================================
    # SIDEBAR DESIGN
    # =====================================

    sidebar = ft.Container(
        content=ft.Column(
            controls=[
                # LOGO

                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text("🏓", size=28),

                            ft.Text(
                                "PICKLEBALL",
                                size=15,
                                weight=ft.FontWeight.BOLD,
                                color=WHITE,
                            ),
                        ],
                        spacing=5,
                    ),
                    bgcolor="#002653",
                    padding=10,
                    border_radius=10,
                ),

                # MENU

                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                "MAIN MENU",
                                size=12,
                                color="#DBE0E7",
                                weight=ft.FontWeight.BOLD,
                            ),

                            create_menu_item("🏠", "Dashboard"),
                            create_menu_item("👥", "Players"),
                            create_menu_item("🕘", "History"),
                            create_menu_item("🏓", "Courts"),
                            create_menu_item("⚙️", "Settings"),
                        ],
                        spacing=8,
                    ),
                    bgcolor="#002653",
                    padding=12,
                    border_radius=12,
                ),

                # SIDEBAR FOOTER

                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text("🏓", size=40),

                            ft.Text(
                                "PLAY WITH PASSION",
                                size=11,
                                color=WHITE,
                                weight=ft.FontWeight.BOLD,
                            ),

                            ft.Text(
                                "•••••",
                                size=16,
                                color="#4C91D9",
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=5,
                    ),
                    bgcolor="#003B80",
                    padding=15,
                    border_radius=12,
                ),
            ],
            spacing=15,
            expand=True,
        ),
        bgcolor="#002B5B",
        padding=10,
        width=210,
    )

    # Set Dashboard selected initially
    update_menu_styles()

    # =====================================
    # MAIN APP LAYOUT
    # =====================================

    page.add(
        ft.Row(
            controls=[
                sidebar,

                ft.Container(
                    content=ft.Column(
                        controls=[
                            header,
                            ft.Divider(),
                            main_content,
                        ],
                        spacing=5,
                        expand=True,
                    ),
                    bgcolor="#F1F5F9",
                    padding=12,
                    expand=True,
                ),
            ],
            spacing=0,
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
    )

    # =====================================
    # LIVE SEARCH
    # =====================================

    search_player.on_change = lambda e: refresh_players()

    # =====================================
    # INITIAL REFRESH
    # =====================================

    refresh_players()
    refresh_history()
    refresh_courts()


if __name__ == "__main__":
    ft.run(main)