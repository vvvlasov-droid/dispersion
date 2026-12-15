#define UNICODE
#define _UNICODE
#include <windows.h>
#include <wchar.h>
#include <stdio.h>
int WINAPI wWinMain(HINSTANCE a,HINSTANCE b,PWSTR args,int show) {
    wchar_t root[32768],exe[32768],cmd[32768],tmp[32768];
    if (!GetModuleFileNameW(NULL,root,32768)) return 1;
    wchar_t *slash=wcsrchr(root,L'\\'); if (!slash) return 1; *slash=0;
    SetEnvironmentVariableW(L"DISPERSION_HOME",root);
    swprintf(tmp,32768,L"%ls\\work",root);CreateDirectoryW(tmp,NULL);
    swprintf(tmp,32768,L"%ls\\work\\tmp",root);CreateDirectoryW(tmp,NULL);
    SetEnvironmentVariableW(L"TEMP",tmp);SetEnvironmentVariableW(L"TMP",tmp);SetEnvironmentVariableW(L"TMPDIR",tmp);
    swprintf(exe,32768,L"%ls\\runtime\\pythonw.exe",root);
    if (wcslen(root)*2+wcslen(args)+100>=32768) return 2;
    swprintf(cmd,32768,L"\"%ls\" \"%ls\\app\\bootstrap.py\" %ls",exe,root,args);
    STARTUPINFOW si={0};si.cb=sizeof(si);PROCESS_INFORMATION pi={0};
    if (!CreateProcessW(exe,cmd,NULL,NULL,FALSE,CREATE_UNICODE_ENVIRONMENT,NULL,root,&si,&pi)) {
        MessageBoxW(NULL,L"Не удалось запустить программу. Распакуйте весь архив в папку с правом записи. Проверьте наличие runtime\\pythonw.exe.",L"Дисперсия",MB_ICONERROR);return 1;
    }
    CloseHandle(pi.hThread);WaitForSingleObject(pi.hProcess,INFINITE);DWORD code=1;GetExitCodeProcess(pi.hProcess,&code);CloseHandle(pi.hProcess);return (int)code;
}
