#!/usr/bin/env python3
"""CLI for apig."""
import argparse


def main():
    parser = argparse.ArgumentParser(description="apig")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    args = parser.parse_args()
    
    print("apig CLI")


if __name__ == "__main__":
    main()
