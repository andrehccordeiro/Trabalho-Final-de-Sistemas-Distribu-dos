#!/usr/bin/env python3
"""
Script de Validação do Projeto
Verifica se todos os arquivos necessários estão presentes
"""
import os
import sys
from pathlib import Path

# Cores para terminal
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def check_file(filepath, base_path):
    """Verifica se um arquivo existe"""
    full_path = base_path / filepath
    exists = full_path.exists()
    symbol = f"{Colors.GREEN}✅{Colors.ENDC}" if exists else f"{Colors.RED}❌{Colors.ENDC}"
    print(f"{symbol} {filepath}")
    return exists

def check_directory(dirpath, base_path):
    """Verifica se um diretório existe"""
    full_path = base_path / dirpath
    exists = full_path.exists() and full_path.is_dir()
    symbol = f"{Colors.GREEN}✅{Colors.ENDC}" if exists else f"{Colors.RED}❌{Colors.ENDC}"
    print(f"{symbol} {dirpath}/")
    return exists

def main():
    print(f"\n{Colors.BOLD}{Colors.BLUE}🔍 VALIDAÇÃO DO PROJETO - SISTEMA DE CHAT DISTRIBUÍDO{Colors.ENDC}\n")

    # Diretório base do projeto
    base_path = Path(__file__).parent.parent
    print(f"📂 Diretório do projeto: {base_path}\n")

    results = {
        'arquivos_criticos': [],
        'dockerfiles': [],
        'requirements': [],
        'estrutura_auth': [],
        'estrutura_chat': [],
        'frontend': [],
        'scripts': [],
        'documentacao': []
    }

    # 1. ARQUIVOS CRÍTICOS
    print(f"{Colors.BOLD}1️⃣ ARQUIVOS CRÍTICOS{Colors.ENDC}")
    arquivos_criticos = [
        'docker-compose.yml',
        'README.md',
        'QUICKSTART.md',
        'RELATORIO.md'
    ]
    for arquivo in arquivos_criticos:
        results['arquivos_criticos'].append(check_file(arquivo, base_path))

    # 2. DOCKERFILES
    print(f"\n{Colors.BOLD}2️⃣ DOCKERFILES{Colors.ENDC}")
    dockerfiles = [
        'main/auth_service/Dockerfile',
        'main/chat_service/Dockerfile',
        'frontend/Dockerfile'
    ]
    for arquivo in dockerfiles:
        results['dockerfiles'].append(check_file(arquivo, base_path))

    # 3. REQUIREMENTS
    print(f"\n{Colors.BOLD}3️⃣ REQUIREMENTS{Colors.ENDC}")
    requirements = [
        'main/auth_service/requirements.txt',
        'main/chat_service/requirements.txt',
        'frontend/package.json'
    ]
    for arquivo in requirements:
        results['requirements'].append(check_file(arquivo, base_path))

    # 4. ESTRUTURA AUTH SERVICE (DDD)
    print(f"\n{Colors.BOLD}4️⃣ AUTH SERVICE - ESTRUTURA DDD{Colors.ENDC}")
    auth_structure = [
        'main/auth_service/src/domain',
        'main/auth_service/src/domain/entities',
        'main/auth_service/src/domain/repositories',
        'main/auth_service/src/domain/value_objects',
        'main/auth_service/src/application',
        'main/auth_service/src/application/use_cases',
        'main/auth_service/src/application/services',
        'main/auth_service/src/infrastructure',
        'main/auth_service/src/infrastructure/database',
        'main/auth_service/src/infrastructure/repositories',
        'main/auth_service/src/infrastructure/services',
        'main/auth_service/src/presentation',
        'main/auth_service/src/presentation/controllers',
        'main/auth_service/src/presentation/models'
    ]
    for directory in auth_structure:
        results['estrutura_auth'].append(check_directory(directory, base_path))

    # 5. ESTRUTURA CHAT SERVICE (DDD)
    print(f"\n{Colors.BOLD}5️⃣ CHAT SERVICE - ESTRUTURA DDD{Colors.ENDC}")
    chat_structure = [
        'main/chat_service/src/domain',
        'main/chat_service/src/domain/entities',
        'main/chat_service/src/domain/repositories',
        'main/chat_service/src/application',
        'main/chat_service/src/application/use_cases',
        'main/chat_service/src/infrastructure',
        'main/chat_service/src/infrastructure/database',
        'main/chat_service/src/infrastructure/repositories',
        'main/chat_service/src/presentation',
        'main/chat_service/src/presentation/controllers'
    ]
    for directory in chat_structure:
        results['estrutura_chat'].append(check_directory(directory, base_path))

    # 6. FRONTEND
    print(f"\n{Colors.BOLD}6️⃣ FRONTEND{Colors.ENDC}")
    frontend_files = [
        'frontend/src',
        'frontend/src/pages',
        'frontend/src/services',
        'frontend/src/types',
        'frontend/public'
    ]
    for directory in frontend_files:
        results['frontend'].append(check_directory(directory, base_path))

    # 7. SCRIPTS
    print(f"\n{Colors.BOLD}7️⃣ SCRIPTS{Colors.ENDC}")
    scripts = [
        'scripts/init_db.sql',
        'scripts/load_test.py'
    ]
    for arquivo in scripts:
        results['scripts'].append(check_file(arquivo, base_path))

    # 8. DOCUMENTAÇÃO
    print(f"\n{Colors.BOLD}8️⃣ DOCUMENTAÇÃO{Colors.ENDC}")
    docs = [
        'docs/SD_TP_Final.pdf',
        'GUIA_VALIDACAO.md',
        'CHECKLIST_PRE_EXECUCAO.md'
    ]
    for arquivo in docs:
        results['documentacao'].append(check_file(arquivo, base_path))

    # RESUMO
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.ENDC}")
    print(f"{Colors.BOLD}📊 RESUMO DA VALIDAÇÃO{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.ENDC}\n")

    total_checks = 0
    total_passed = 0

    for categoria, checks in results.items():
        passed = sum(checks)
        total = len(checks)
        total_checks += total
        total_passed += passed

        percentage = (passed / total * 100) if total > 0 else 0
        color = Colors.GREEN if percentage == 100 else Colors.YELLOW if percentage >= 80 else Colors.RED

        categoria_formatada = categoria.replace('_', ' ').title()
        print(f"{color}{categoria_formatada}: {passed}/{total} ({percentage:.0f}%){Colors.ENDC}")

    print(f"\n{Colors.BOLD}{'='*60}{Colors.ENDC}")
    final_percentage = (total_passed / total_checks * 100) if total_checks > 0 else 0
    final_color = Colors.GREEN if final_percentage == 100 else Colors.YELLOW if final_percentage >= 90 else Colors.RED

    print(f"{Colors.BOLD}TOTAL: {final_color}{total_passed}/{total_checks} ({final_percentage:.1f}%){Colors.ENDC}")
    print(f"{Colors.BOLD}{'='*60}{Colors.ENDC}\n")

    # MENSAGEM FINAL
    if final_percentage == 100:
        print(f"{Colors.GREEN}{Colors.BOLD}✅ PROJETO COMPLETO E PRONTO PARA EXECUTAR!{Colors.ENDC}")
        print(f"\n{Colors.BLUE}Para iniciar o sistema:{Colors.ENDC}")
        print(f"{Colors.YELLOW}docker-compose up --build{Colors.ENDC}\n")
        return 0
    elif final_percentage >= 90:
        print(f"{Colors.YELLOW}{Colors.BOLD}⚠️  PROJETO QUASE COMPLETO - PEQUENOS AJUSTES NECESSÁRIOS{Colors.ENDC}\n")
        return 1
    else:
        print(f"{Colors.RED}{Colors.BOLD}❌ PROJETO INCOMPLETO - ARQUIVOS FALTANDO{Colors.ENDC}\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())

