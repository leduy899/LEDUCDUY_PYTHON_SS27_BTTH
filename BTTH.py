from abc import ABC, abstractmethod
import re

class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number: str, account_name: str):
        if not self.validate_account_number(account_number):
            raise ValueError("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        self.account_number = account_number
        self.account_name = account_name 
        self.__balance = 0.0  

    @property
    def account_name(self):
        return self._account_name

    @account_name.setter
    def account_name(self, value: str):
        self._account_name = " ".join(value.strip().split()).upper()

    @property
    def balance(self):
        return self.__balance

    def _modify_balance(self, amount: float):
        self.__balance += amount

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        return bool(re.fullmatch(r'\d{10}', str(account_number)))
    @classmethod
    def update_bank_name(cls, new_name: str):
        cls.bank_name = new_name

    @abstractmethod
    def deposit(self, amount: float):
        pass

    @abstractmethod
    def withdraw(self, amount: float):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance


class SavingsAccount(BaseAccount):

    def __init__(self, account_number: str, account_name: str, interest_rate: float):
        super().__init__(account_number, account_name)
        self.interest_rate = interest_rate

    def deposit(self, amount: float):
        if amount > 0:
            self._modify_balance(amount)

    def withdraw(self, amount: float):
        fee = amount * 0.02
        total_deduction = amount + fee
        if self.balance >= total_deduction:
            self._modify_balance(-total_deduction)
            print(f"Rút tiền thành công!")
            print(f"Số tiền rút: {amount:,.0f} VND")
            print(f"Phí phạt rút trước hạn (2%): {fee:,.0f} VND")
            print(f"Số dư còn lại: {self.balance:,.0f} VND")
        else:
            print("Giao dịch thất bại: Số dư không đủ để rút và trả phí phạt.")

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._modify_balance(interest)
        return interest


class CreditAccount(BaseAccount):
    def __init__(self, account_number: str, account_name: str, credit_limit: float):
        super().__init__(account_number, account_name)
        self.credit_limit = credit_limit

    def deposit(self, amount: float):
        if amount > 0:
            self._modify_balance(amount)

    def withdraw(self, amount: float):
        if (self.balance - amount) >= -self.credit_limit:
            self._modify_balance(-amount)
            print(f"Rút tiền thành công! (Sử dụng hạn mức thấu chi)")
            print(f"Số tiền rút: {amount:,.0f} VND")
            print(f"Số dư hiện tại: {self.balance:,.0f} VND")
        else:
            print("LỖI: Vượt quá hạn mức thấu chi cho phép.")


class DigitalPremiumMixin:
    def cashback_reward(self, amount: float):
        if amount > 5000000:
            cashback = amount * 0.01
            return cashback
        return 0


class HybridAccount(DigitalPremiumMixin, SavingsAccount):

    def __init__(self, account_number: str, account_name: str, interest_rate: float):
        super().__init__(account_number, account_name, interest_rate)

    def deposit(self, amount: float):
        # Tái sử dụng logic nạp tiền của SavingsAccount
        super().deposit(amount)
        reward = self.cashback_reward(amount)
        if reward > 0:
            self._modify_balance(reward)
            print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({reward:,.0f} VND) vào tài khoản!")


class VNPayGateway:
    def execute_pay(self, account: BaseAccount, amount: float):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)

class ViettelMoneyGateway:
    def execute_pay(self, account: BaseAccount, amount: float):
        print(f"[Viettel Money]: Đang xử lý giao dịch qua cổng mã hóa...")
        account.withdraw(amount)

def process_payment(payment_gateway, account, amount):

    try:
        payment_gateway.execute_pay(account, amount)
        print("Xác thực thanh toán bằng Duck Typing thành công!")
    except AttributeError:
        print("LỖI: Cổng thanh toán không hợp lệ hoặc chưa được tích hợp.")


def display_menu():
    print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
    print("1. Mở tài khoản mới (Chọn loại tài khoản)")
    print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
    print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
    print("4. Tích lũy / Áp dụng lãi suất định kỳ")
    print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
    print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
    print("7. Thoát chương trình")
    print("==============================================")

def main():
    accounts = []
    current_account = None
    while True:
        display_menu()
        choice = input("Chọn chức năng (1-7): ")

        if choice == '1':
            print("--- CHỌN LOẠI TÀI KHOẢN ---")
            print("1. Savings Account (Tài khoản Tiết kiệm)")
            print("2. Credit Account (Tài khoản Tín dụng)")
            print("3. Hybrid Account (Tài khoản Đa năng)")
            type_choice = input("Chọn loại tài khoản (1-3): ")
            
            acc_num = input("Nhập số tài khoản 10 chữ số: ")
            acc_name = input("Nhập tên chủ tài khoản: ")

            try:
                if type_choice == '1':
                    rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
                    acc = SavingsAccount(acc_num, acc_name, rate)
                    print("\nMở tài khoản Tiết kiệm thành công!")
                elif type_choice == '2':
                    limit = float(input("Nhập hạn mức tín dụng (VND): "))
                    acc = CreditAccount(acc_num, acc_name, limit)
                    print("\nMở tài khoản Tín dụng thành công!")
                elif type_choice == '3':
                    rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
                    acc = HybridAccount(acc_num, acc_name, rate)
                    print("\nMở tài khoản Đa năng (Hybrid) thành công!")
                else:
                    print("Lựa chọn loại tài khoản không hợp lệ.")
                    continue
                
                accounts.append(acc)
                current_account = acc
                print(f"Chủ tài khoản: {acc.account_name}")
            
            except ValueError as ve:
                print(ve)

        elif choice == '2':
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
            
            print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
            print(f"Loại tài khoản: {current_account.__class__.__name__}")
            print(f"Ngân hàng: {current_account.bank_name}")
            print(f"Số tài khoản: {current_account.account_number}")
            print(f"Chủ tài khoản: {current_account.account_name}")
            print(f"Số dư: {current_account.balance:,.0f} VND")
            
            if hasattr(current_account, 'interest_rate'):
                print(f"Lãi suất: {current_account.interest_rate * 100}% / năm")
            if hasattr(current_account, 'credit_limit'):
                print(f"Hạn mức thấu chi: {current_account.credit_limit:,.0f} VND")
                
            print("\n[MRO - Method Resolution Order]:")
            mro_list = [cls.__name__ for cls in current_account.__class__.__mro__]
            print(" -> ".join(mro_list))

        elif choice == '3':
            if not current_account:
                print("Vui lòng mở tài khoản trước!")
                continue
            
            print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
            print("1. Nạp tiền")
            print("2. Rút tiền")
            tx_choice = input("Chọn giao dịch (1-2): ")
            
            if tx_choice == '1':
                amount = float(input("Nhập số tiền nạp: "))
                current_account.deposit(amount)
                print("Nạp tiền thành công!")
                print(f"Số dư mới: {current_account.balance:,.0f} VND")
            elif tx_choice == '2':
                amount = float(input("Nhập số tiền cần rút: "))
                # Logic đa hình (Polymorphism): python tự biết gọi withdraw() của class nào.
                current_account.withdraw(amount)

        elif choice == '4':
            if not current_account:
                print("Vui lòng mở tài khoản trước!")
                continue
            
            # Kiểm tra xem tài khoản có hỗ trợ tính lãi không
            if hasattr(current_account, 'apply_interest'):
                print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
                print(f"Số dư trước tính lãi: {current_account.balance:,.0f} VND")
                print(f"Lãi suất năm: {current_account.interest_rate * 100}%")
                interest_earned = current_account.apply_interest()
                print(f"Tiền lãi nhận được: +{interest_earned:,.0f} VND")
                print(f"Số dư mới sau khi cộng lãi: {current_account.balance:,.0f} VND")
            else:
                print("Tài khoản Tín dụng không hỗ trợ tính năng sinh lãi định kỳ.")

        elif choice == '5':
            if len(accounts) < 2:
                print("Cần ít nhất 2 tài khoản trong hệ thống để thực hiện so sánh. Vui lòng mở thêm.")
                continue
            
            print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
            print(f"Tài khoản hiện tại (A): {current_account.account_name} (Số dư: {current_account.balance:,.0f} VND)")
            print("Danh sách các tài khoản khác:")
            other_accounts = [acc for acc in accounts if acc != current_account]
            
            for idx, acc in enumerate(other_accounts):
                print(f"{idx + 1}. {acc.account_number} ({acc.account_name} - Số dư: {acc.balance:,.0f} VND)")
            
            try:
                target_idx = int(input("Chọn tài khoản đối ứng (B) theo STT: ")) - 1
                if target_idx < 0 or target_idx >= len(other_accounts):
                    raise IndexError
                
                target_account = other_accounts[target_idx]
                
                # Sử dụng toán tử __lt__
                if current_account < target_account:
                    print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B.")
                else:
                    print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A LỚN HƠN HOẶC BẰNG số dư tài khoản B.")
                
                # Sử dụng toán tử __add__
                total_balance = current_account + target_account
                print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total_balance:,.0f} VND.")
            except (ValueError, IndexError):
                print("Lựa chọn không hợp lệ.")

        elif choice == '6':
            if not current_account:
                print("Vui lòng mở tài khoản trước!")
                continue
                
            print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
            print("1. Thanh toán qua VNPay")
            print("2. Thanh toán qua Viettel Money")
            gw_choice = input("Chọn cổng thanh toán (1-2): ")
            amount = float(input("Nhập số tiền hóa đơn: "))
            
            if gw_choice == '1':
                gateway = VNPayGateway()
            elif gw_choice == '2':
                gateway = ViettelMoneyGateway()
            else:
                # Test Bẫy 4: Đối tượng rác không có hàm execute_pay
                gateway = "FakeGateway" 
            
            process_payment(gateway, current_account, amount)
            print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND (nếu thành công).")
            print(f"Số dư mới: {current_account.balance:,.0f} VND")

        elif choice == '7':
            print("\nCảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng nhập từ 1 đến 7.")

if __name__ == "__main__":
    main()
