from abc import ABC, abstractmethod

class Champion(ABC):
    """
    Lớp cơ sở trừu tượng làm khuôn mẫu cho toàn bộ hệ thống quân cờ (Champions).
    Ngăn chặn việc khởi tạo trực tiếp tướng không có hệ tộc.
    """
    def __init__(self, champion_id: str, name: str, base_hp: int, base_atk: int):
        # Bẫy dữ liệu 2: Xử lý chỉ số âm hoặc bằng 0
        if base_hp <= 0:
            base_hp = 100
        if base_atk <= 0:
            base_atk = 100
            
        self.champion_id = champion_id.strip().upper()
        self.name = name.strip()
        self.base_hp = base_hp
        self.base_atk = base_atk

    @abstractmethod
    def calculate_skill_damage(self) -> float:
        """Phương thức trừu tượng bắt buộc các lớp con phải tự định nghĩa."""
        pass

    def get_combat_power(self) -> float:
        """Tính điểm chiến lực tổng hợp: Máu + Sát thương kỹ năng * 1.5"""
        return self.base_hp + (self.calculate_skill_damage() * 1.5)

    def __add__(self, other):
        """Nạp chồng toán tử + để cộng dồn điểm chiến lực."""
        if isinstance(other, Champion):
            return self.get_combat_power() + other.get_combat_power()
        elif isinstance(other, (int, float)):
            return self.get_combat_power() + other
        return NotImplemented

    def __radd__(self, other):
        """Hỗ trợ cộng đảo chiều (ví dụ: 0 + Champion) trong vòng lặp tính tổng."""
        if isinstance(other, (int, float)):
            return other + self.get_combat_power()
        return NotImplemented

    def __gt__(self, other) -> bool:
        """Nạp chồng toán tử > để so sánh điểm chiến lực giữa 2 quân cờ."""
        if not isinstance(other, Champion):
            return NotImplemented
        return self.get_combat_power() > other.get_combat_power()


class Warrior(Champion):
    """Lớp cụ thể đại diện cho hệ tộc Chiến binh (Warrior)."""
    def __init__(self, champion_id: str, name: str, base_hp: int, base_atk: int, shield_bonus: int):
        super().__init__(champion_id, name, base_hp, base_atk)
        if shield_bonus < 0:
            shield_bonus = 0
        self.shield_bonus = shield_bonus

    def calculate_skill_damage(self) -> float:
        """Ghi đè: Sát thương kỹ năng = base_atk * 2 + shield_bonus"""
        return (self.base_atk * 2) + self.shield_bonus


class Mage(Champion):
    """Lớp cụ thể đại diện cho hệ tộc Pháp sư (Mage)."""
    def __init__(self, champion_id: str, name: str, base_hp: int, base_atk: int, ability_power: float):
        super().__init__(champion_id, name, base_hp, base_atk)
        if ability_power <= 0:
            ability_power = 1.0
        self.ability_power = ability_power

    def calculate_skill_damage(self) -> float:
        """Ghi đè: Sát thương kỹ năng = base_atk * ability_power"""
        return self.base_atk * self.ability_power


def display_pool(champion_pool: dict):
    """Chức năng 1: Hiển thị bể tướng hiện có dưới dạng bảng trực quan."""
    print("\n--- DANH SÁCH QUÂN CỜ TRONG BỂ TƯỚNG ---")
    print(f"{'Mã':<8} | {'Tên tướng':<18} | {'Hệ':<8} | {'HP':<6} | {'ATK':<6} | {'Chỉ số riêng':<18} | {'Chiến lực'}")
    print("-" * 85)
    for champ in champion_pool.values():
        class_name = champ.__class__.__name__
        if isinstance(champ, Warrior):
            unique_stat = f"Armor: {champ.shield_bonus}"
        elif isinstance(champ, Mage):
            unique_stat = f"AP: {champ.ability_power}"
        else:
            unique_stat = "None"
            
        print(f"{champ.champion_id:<8} | {champ.name:<18} | {class_name:<8} | "
              f"{champ.base_hp:<6} | {champ.base_atk:<6} | {unique_stat:<18} | {champ.get_combat_power():.0f}")
    print("-" * 85)


def add_champion(champion_pool: dict):
    """Chức năng 2: Thêm quân cờ mới vào bể tướng kèm bẫy trùng mã và bắt lỗi nhập."""
    print("\n--- THÊM QUÂN CỜ MỚI ---")
    print("Chọn hệ tướng: 1 - Warrior | 2 - Mage")
    choice = input("Lựa chọn của bạn: ").strip()
    
    if choice not in ['1', '2']:
        print("Lựa chọn hệ tướng không hợp lệ!")
        return

    champ_id = input("Nhập mã tướng: ").strip().upper()
    # Bẫy dữ liệu 4: Kiểm tra trùng mã tướng
    if champ_id in champion_pool:
        print(f"Lỗi: Mã tướng [{champ_id}] đã tồn tại trong hệ thống!")
        return

    name = input("Nhập tên tướng: ").strip()
    
    # Ép kiểu an toàn bằng try-except tránh crash ứng dụng khi nhập chữ
    try:
        hp = int(input("Nhập HP: "))
        atk = int(input("Nhập ATK: "))
        
        if choice == '1':
            armor = int(input("Nhập Armor (Giáp cộng thêm): "))
            new_champ = Warrior(champ_id, name, hp, atk, armor)
            system_type = "Warrior"
        else:
            ap = float(input("Nhập Hệ số Sức mạnh phép thuật (AP): "))
            new_champ = Mage(champ_id, name, hp, atk, ap)
            system_type = "Mage"
            
        champion_pool[champ_id] = new_champ
        print(f"\nThêm tướng {system_type} thành công!")
        print(f"Mã: {new_champ.champion_id} | Tên: {new_champ.name} | Chiến lực: {new_champ.get_combat_power():.0f}")
        
    except ValueError:
        print("Lỗi: Bạn phải nhập chữ số cho các trường chỉ số cơ bản hoặc chỉ số riêng!")


def compare_champions(champion_pool: dict):
    """Chức năng 3: So sánh 2 quân cờ dựa trên nạp chồng toán tử >"""
    print("\n--- SO SÁNH SỨC MẠNH 2 QUÂN CỜ ---")
    id1 = input("Nhập mã tướng thứ nhất: ").strip().upper()
    id2 = input("Nhập mã tướng thứ hai: ").strip().upper()

    # Bẫy dữ liệu 3: Mã tướng không tồn tại
    if id1 not in champion_pool:
        print(f"Mã tướng [{id1}] không hợp lệ, bỏ qua!")
        return
    if id2 not in champion_pool:
        print(f"Mã tướng [{id2}] không hợp lệ, bỏ qua!")
        return

    c1 = champion_pool[id1]
    c2 = champion_pool[id2]

    print("\nThông tin so sánh:")
    print(f"{c1.champion_id} - {c1.name} | Hệ: {c1.__class__.__name__} | Chiến lực: {c1.get_combat_power():.0f}")
    print(f"{c2.champion_id} - {c2.name} | Hệ: {c2.__class__.__name__} | Chiến lực: {c2.get_combat_power():.0f}")
    
    print("\nKết quả:")
    if c1 > c2:
        print(f"{c1.champion_id} - {c1.name} mạnh hơn {c2.champion_id} - {c2.name}.")
    elif c2 > c1:
        print(f"{c2.champion_id} - {c2.name} mạnh hơn {c1.champion_id} - {c1.name}.")
    else:
        print(f"Hai quân cờ {c1.name} và {c2.name} cân tài cân sức!")


def calculate_team_power(champion_pool: dict):
    """Chức năng 4: Tính tổng chiến lực đội hình ra sân bằng toán tử +"""
    print("\n--- TÍNH TỔNG CHIẾN LỰC ĐỘI HÌNH RA SÂN ---")
    raw_input = input("Nhập danh sách mã tướng, cách nhau bằng dấu phẩy: ")
    
    # Tách chuỗi và chuẩn hóa dữ liệu đầu vào
    input_ids = [mã.strip().upper() for mã in raw_input.split(",") if mã.strip()]
    
    if not input_ids:
        print("Đội hình trống!")
        return

    valid_team = []
    print("\nDanh sách đội hình:")
    stt = 1
    for cid in input_ids:
        # Bẫy dữ liệu 3: Mã không hợp lệ thì bỏ qua, không crash hệ thống
        if cid in champion_pool:
            champ = champion_pool[cid]
            valid_team.append(champ)
            print(f"{stt}. {champ.champion_id} - {champ.name} | Chiến lực: {champ.get_combat_power():.0f}")
            stt += 1
        else:
            print(f"[CẢNH BÁO] Mã tướng [{cid}] không tồn tại, hệ thống đã tự động bỏ qua!")

    if not valid_team:
        print("Không có quân cờ hợp lệ nào trong đội hình để tính toán.")
        return

    # Sử dụng nạp chồng toán tử + để cộng tích lũy từ 0
    total_power = sum(valid_team)
    print(f"\nTổng chiến lực đội hình: {total_power:.0f}")


def main():
    # Khởi tạo bể tướng mặc định ban đầu theo yêu cầu
    champion_pool = {
        "WAR01": Warrior("WAR01", "Rikkei Knight", 1200, 300, 150),
        "WAR02": Warrior("WAR02", "Steel Guardian", 1500, 250, 200),
        "MAG01": Mage("MAG01", "Rikkei Wizard", 800, 500, 1.5)
    }

    while True:
        print("\n================ RIKKEI RPG MENU ================")
        print("1. Hiển thị bể tướng hiện có")
        print("2. Thêm quân cờ mới")
        print("3. So sánh 2 quân cờ")
        print("4. Tính tổng chiến lực Đội Hình Ra Sân")
        print("5. Thoát chương trình")
        print("=================================================")
        
        choice = input("Chọn chức năng (1-5): ").strip()
        
        if choice == '1':
            display_pool(champion_pool)
        elif choice == '2':
            add_champion(champion_pool)
        elif choice == '3':
            compare_champions(champion_pool)
        elif choice == '4':
            calculate_team_power(champion_pool)
        elif choice == '5':
            print("\nCảm ơn bạn đã sử dụng Rikkei RPG - Auto-Battler Manager!")
            break
        else:
            print("Lựa chọn sai, vui lòng nhập lại từ 1 đến 5!")

if __name__ == "__main__":
    main()