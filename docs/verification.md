# Проверка работы по шагам

Для каждого этапа открывайте PowerShell в его папке, где лежит run.bat.
Можно пользоваться отдельными копиями stages, не переключая Git.
В каждом этапе доступны run.bat, test.bat, run.sh и test.sh.

Нужен Python 3.10+. Устанавливать библиотеки не требуется.
Если py не найден, задайте путь к своему Python, например:

```powershell
$env:PYTHON_EXE = "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe"
```

## Этап 1 — поля команд

Из папки stages/stage1:

```powershell
.\run.bat assemble -i examples/spec.asm -o output/spec.bin --test
.\test.bat
```

Ожидается 10 тестов и OK. Вывод ассемблера:

```text
Parsed instructions: 4
A=1, B=107, C=5
A=5, B=2, C=416
A=0, B=88, C=2, D=6
A=6, B=5, C=379
```

На этом этапе бинарный файл ещё не создаётся.

## Этап 2 — машинный код

Из папки stages/stage2:

```powershell
.\run.bat assemble -i examples/spec.asm -o output/spec.bin --test
Format-Hex output/spec.bin
.\test.bat
```

Ожидается 26 тестов и OK. Четыре команды должны дать ровно 12 байт:

```text
59 03 28 15 68 00 C0 42 06 EE 5E 00
```

## Этап 3 — копирование массива

Из папки stages/stage3:

```powershell
.\run.bat assemble -i examples/copy.asm -o output/copy.bin
.\run.bat run -i output/copy.bin -o output/copy.xml --start 1100 --end 1105
Get-Content output/copy.xml -Encoding UTF8
.\test.bat
```

Ожидается 49 тестов и OK. Выполняются 14 команд.
В разделе words дампа находятся -7, 0, 25 по адресам 1100, 1102, 1104.

Чтобы проверить исходный массив, выполните тот же бинарный файл ещё раз
с другим диапазоном. Пример каждый раз сам создаёт исходные данные:

```powershell
.\run.bat run -i output/copy.bin -o output/source.xml --start 1000 --end 1005
```

Исходный массив также должен содержать -7, 0, 25.
На третьем этапе sgn ещё не выполняется — это задача следующего этапа.

## Этап 4 — знак числа

Из папки stages/stage4:

```powershell
.\run.bat assemble -i examples/sign.asm -o output/sign.bin
.\run.bat run -i output/sign.bin -o output/sign.xml --start 1000 --end 1005
Get-Content output/sign.xml -Encoding UTF8
.\test.bat
```

Ожидается 54 теста и OK. Выполняются 13 команд.
В разделе words находятся -1, 0, 1 вместо исходных -7, 0, 25.

## Этап 5 — три вектора по десять элементов

Откройте финальную папку uvm-variant31 либо stages/stage5:

```powershell
.\scripts\demo.bat
.\test.bat
```

Ожидается 57 тестов и OK. Демонстрация проверяет контрольные байты,
копирование, sgn и три вектора. Итог: All examples passed.

| Пример | Значения в words |
| --- | --- |
| mixed | -1, 1, 0, -1, 1, 0, 1, -1, 1, -1 |
| zeros | 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 |
| limits | -1, 1, -1, 1, 0, -1, 1, 0, -1, 1 |

Каждая векторная программа содержит 41 команду, её бинарный файл — 123 байта.
Данные заменяются на месте по тем же адресам 1000, 1002, …, 1018.
XML после общей демонстрации лежат в output/vectors.

```powershell
Get-Content output/vectors/mixed.xml -Encoding UTF8
Get-Content output/vectors/zeros.xml -Encoding UTF8
Get-Content output/vectors/limits.xml -Encoding UTF8
```

Для ручного запуска одного примера:

```powershell
.\run.bat assemble -i examples/vectors/mixed.asm -o output/mixed.bin
.\run.bat run -i output/mixed.bin -o output/mixed.xml --start 1000 --end 1019
```

## Ошибки

```powershell
.\scripts\demo_errors.bat
```

Проверяются неверный регистр, неверный синтаксис, константа вне диапазона,
неизвестный код операции, неправильный диапазон дампа и отсутствие
обязательных параметров. Итог: All expected errors were handled.

Программа сообщает Error и возвращает 1 для ошибок файла, синтаксиса
или исполнения. Для ошибок параметров argparse возвращает 2.
Сразу после команды код можно проверить так:

```powershell
$LASTEXITCODE
```

При проверке защиты от перезаписи не используйте ценные пользовательские
файлы: эти случаи уже покрыты тестами с временными файлами.
