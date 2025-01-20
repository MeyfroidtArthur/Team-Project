class VerborgenCijfers:
    def __init__(self, rood, blauw, groen, geel):
        self.numbers = {
            'rood': rood,
            'blauw': blauw,
            'groen': groen,
            'geel': geel
        }
    
    def controleer_alle_cijfers(self, input_numbers):
        for kleur, nummer in self.numbers.items():
            if kleur not in input_numbers or input_numbers[kleur] != nummer:
                return False
        return True


