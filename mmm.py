def mmm(capital : int):
    
    first_quater  = 0.2 * capital / 4
    print(first_quater)
    print(first_quater + capital)
    second_quater = 0.2 * (capital + first_quater) / 4
    print(second_quater)
    print(second_quater + capital + first_quater)
    third_quater = 0.2 * (capital + second_quater + first_quater) / 4
    print(third_quater)
    print(third_quater + capital + second_quater + first_quater)
    final_quater = 0.2 * (capital + third_quater + second_quater + first_quater) / 4
    print(final_quater)
    print(final_quater + capital + third_quater + second_quater + first_quater)
    
mmm(40000000)
#id=SERVICE-DBF1B3050E5E1B8B


def mmm2(p: int, r: float , n: int, t: int):
    A = p*(1+(r/n))**n*t
    print(int(A))

mmm2(100000000, 0.16, 4, 2)