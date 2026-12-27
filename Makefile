{
  "file": "ris.exe",
  "source": "ris.exe",
  "sizeBytes": 11719168,
  "format": "PE32+",
  "kind": "EXE",
  "architecture": "x86-64",
  "machine": "0x8664",
  "subsystem": "Windows GUI",
  "managed": false,
  "timestamp": 0,
  "timestampUtc": null,
  "linkerVersion": "3.0",
  "entryPointRva": 557184,
  "imageBase": 5368709120,
  "sectionAlignment": 4096,
  "fileAlignment": 512,
  "sizeOfImage": 45674496,
  "checksum": 0,
  "characteristics": [
    "EXECUTABLE_IMAGE",
    "LARGE_ADDRESS_AWARE"
  ],
  "dllCharacteristics": [
    "HIGH_ENTROPY_VA",
    "DYNAMIC_BASE",
    "NX_COMPAT",
    "TERMINAL_SERVER_AWARE"
  ],
  "sections": [
    {
      "name": ".text",
      "virtualAddress": 4096,
      "virtualSize": 5725841,
      "rawSize": 5726208,
      "rawOffset": 1536,
      "flags": [
        "CODE",
        "EXECUTE",
        "READ"
      ]
    },
    {
      "name": ".rdata",
      "virtualAddress": 5730304,
      "virtualSize": 5264584,
      "rawSize": 5264896,
      "rawOffset": 5727744,
      "flags": [
        "INITIALIZED_DATA",
        "READ"
      ]
    },
    {
      "name": ".data",
      "virtualAddress": 10997760,
      "virtualSize": 34446848,
      "rawSize": 513536,
      "rawOffset": 10992640,
      "flags": [
        "INITIALIZED_DATA",
        "READ",
        "WRITE"
      ]
    },
    {
      "name": ".pdata",
      "virtualAddress": 45445120,
      "virtualSize": 131424,
      "rawSize": 131584,
      "rawOffset": 11506176,
      "flags": [
        "INITIALIZED_DATA",
        "READ"
      ]
    },
    {
      "name": ".xdata",
      "virtualAddress": 45580288,
      "virtualSize": 180,
      "rawSize": 512,
      "rawOffset": 11637760,
      "flags": [
        "INITIALIZED_DATA",
        "READ"
      ]
    },
    {
      "name": ".idata",
      "virtualAddress": 45584384,
      "virtualSize": 1404,
      "rawSize": 1536,
      "rawOffset": 11638272,
      "flags": [
        "INITIALIZED_DATA",
        "READ",
        "WRITE"
      ]
    },
    {
      "name": ".reloc",
      "virtualAddress": 45588480,
      "virtualSize": 78728,
      "rawSize": 78848,
      "rawOffset": 11639808,
      "flags": [
        "INITIALIZED_DATA",
        "DISCARDABLE",
        "READ"
      ]
    },
    {
      "name": ".symtab",
      "virtualAddress": 45670400,
      "virtualSize": 4,
      "rawSize": 512,
      "rawOffset": 11718656,
      "flags": [
        "DISCARDABLE",
        "READ"
      ]
    }
  ],
  "dataDirectories": [
    {
      "index": 1,
      "name": "import",
      "rva": 45584384,
      "size": 1404
    },
    {
      "index": 3,
      "name": "exception",
      "rva": 45445120,
      "size": 131424
    },
    {
      "index": 5,
      "name": "baseRelocation",
      "rva": 45588480,
      "size": 78728
    },
    {
      "index": 12,
      "name": "importAddressTable",
      "rva": 10999616,
      "size": 392
    }
  ],
  "authenticode": {
    "certificateTablePresent": false,
    "verified": false,
    "note": "Only the presence and size of the certificate table are reported. No hash is computed, no certificate chain is built, and nothing here is a signature validity check."
  },
  "imports": {
    "libraries": 1,
    "symbols": 48,
    "byLibrary": [
      {
        "name": "kernel32.dll",
        "delayLoad": false,
        "symbols": 48,
        "truncated": false
      }
    ]
  },
  "exports": {
    "library": null,
    "symbols": 0,
    "truncated": false
  },
  "resources": {
    "entries": 0,
    "extracted": 0,
    "iconsReassembled": 0,
    "budgetExhausted": false,
    "inventory": []
  }
} 

и
Imports of ris.exe
==================

kernel32.dll   (48 symbols)
    WriteFile
    WriteConsoleW
    WerSetFlags
    WerGetFlags
    WaitForMultipleObjects
    WaitForSingleObject
    VirtualQuery
    VirtualFree
    VirtualAlloc
    TlsAlloc
    SwitchToThread
    SuspendThread
    SetWaitableTimer
    SetProcessPriorityBoost
    SetEvent
    SetErrorMode
    SetConsoleCtrlHandler
    RtlVirtualUnwind
    RtlLookupFunctionEntry
    ResumeThread
    RaiseFailFastException
    QueryPerformanceCounter
    PostQueuedCompletionStatus
    LoadLibraryExW
    SetThreadContext
    GetThreadContext
    GetSystemInfo
    GetSystemDirectoryA
    GetStdHandle
    GetQueuedCompletionStatusEx
    GetProcessAffinityMask
    GetProcAddress
    GetErrorMode
    GetEnvironmentStringsW
    GetCurrentThreadId
    GetConsoleMode
    FreeEnvironmentSt
    ringsW
    ExitProcess
    DuplicateHandle
    CreateWaitableTimerExW
    CreateThread
    CreateIoCompletionPort
    CreateEventA
    CloseHandle
    AddVectoredExceptionHandler
    AddVectoredContinueHandler
    GetProcAddress
    LoadLibraryExW

    и 
